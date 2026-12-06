#include "Extras/Hue.h"

#if EXTRAS_ENABLED

#include "Config.h"
#include "WordClockState.h"
#include "WordClockTypes/ClockType.hpp"

#include "Led.h"
#include "WordClock.h" // sendMQTTUpdate()
#include <ArduinoJson.h>
#include <WiFi.h>
#include <WiFiUdp.h>
#include <math.h>

extern Led led;

namespace extras {
namespace hue {

namespace {

bool enabled = false;
String lightName = "Wortuhr";
WiFiUDP udp;
bool udpOpen = false;

// The answer to the pairing request; Alexa uses it as user name in the URLs.
constexpr const char *USER_NAME = "2WortuhrAlexaLocalUser0000000000000000";

String macHex() {
    uint8_t m[6];
    WiFi.macAddress(m);
    char buf[13];
    snprintf(buf, sizeof(buf), "%02x%02x%02x%02x%02x%02x", m[0], m[1], m[2],
             m[3], m[4], m[5]);
    return buf;
}

// Light id derived from the MAC, so two clocks in one network do not clash.
uint32_t lightId() {
    uint8_t m[6];
    WiFi.macAddress(m);
    return ((uint32_t)m[3] << 20) | ((uint32_t)m[4] << 12) |
           ((uint32_t)m[5] << 4) | 1u;
}

String uniqueId() {
    uint8_t m[6];
    WiFi.macAddress(m);
    char buf[32];
    snprintf(buf, sizeof(buf), "%02x:%02x:%02x:%02x:%02x:%02x:00:11-01", m[0],
             m[1], m[2], m[3], m[4], m[5]);
    return buf;
}

void reply(WiFiClient &client, const char *type, const String &body) {
    client.printf("HTTP/1.1 200 OK\r\n"
                  "Content-Type: %s\r\n"
                  "Content-Length: %u\r\n"
                  "Connection: close\r\n"
                  "\r\n",
                  type, static_cast<unsigned>(body.length()));
    client.print(body);
}

//------------------------------------------------------------------------------
// Colours
//------------------------------------------------------------------------------

HsbColor fromRgb(float r, float g, float b, float brightness) {
    const float mx = max(r, max(g, b));
    if (mx <= 0) {
        return HsbColor(0, 0, brightness);
    }
    HsbColor c(RgbColor(r / mx * 255, g / mx * 255, b / mx * 255));
    c.B = brightness;
    return c;
}

// CIE xy (Hue colour space) to a colour of the clock
HsbColor fromXy(float x, float y, float brightness) {
    if (y <= 0) {
        return HsbColor(0, 0, brightness);
    }
    const float Y = 1.0f;
    const float X = Y / y * x;
    const float Z = Y / y * (1.0f - x - y);
    float r = X * 1.656492f - Y * 0.354851f - Z * 0.255038f;
    float g = -X * 0.707196f + Y * 1.655397f + Z * 0.036152f;
    float b = X * 0.051713f - Y * 0.121364f + Z * 1.011530f;
    auto gamma = [](float v) {
        v = max(0.0f, v);
        return v <= 0.0031308f ? 12.92f * v
                               : 1.055f * powf(v, 1.0f / 2.4f) - 0.055f;
    };
    return fromRgb(gamma(r), gamma(g), gamma(b), brightness);
}

// Colour temperature in mired (153 = cold white ... 500 = warm white)
HsbColor fromMired(int mired, float brightness) {
    const float k = 10000.0f / constrain(mired, 153, 500); // kelvin / 100
    float r, g, b;
    if (k <= 66) {
        r = 255;
        g = 99.4708025861f * logf(k) - 161.1195681661f;
        b = k <= 19 ? 0 : 138.5177312231f * logf(k - 10) - 305.0447927307f;
    } else {
        r = 329.698727446f * powf(k - 60, -0.1332047592f);
        g = 288.1221695283f * powf(k - 60, -0.0755148492f);
        b = 255;
    }
    return fromRgb(constrain(r, 0, 255) / 255, constrain(g, 0, 255) / 255,
                   constrain(b, 0, 255) / 255, brightness);
}

//------------------------------------------------------------------------------
// Light state
//------------------------------------------------------------------------------

void lightToJson(JsonObject o) {
    const HsbColor c = G.color[Foreground];
    JsonObject st = o.createNestedObject("state");
    st["on"] = led.getState();
    st["bri"] = constrain(static_cast<int>(lroundf(c.B * 254)), 1, 254);
    st["hue"] = static_cast<int>(lroundf(c.H * 65535));
    st["sat"] = static_cast<int>(lroundf(c.S * 254));
    JsonArray xy = st.createNestedArray("xy");
    xy.add(0.3127);
    xy.add(0.3290);
    st["ct"] = 366;
    st["alert"] = "none";
    st["effect"] = "none";
    st["colormode"] = "hs";
    st["mode"] = "homeautomation";
    st["reachable"] = true;
    o["type"] = "Extended color light";
    o["name"] = lightName;
    o["modelid"] = "LCT015";
    o["manufacturername"] = "Philips";
    o["productname"] = "E4";
    o["uniqueid"] = uniqueId();
    o["swversion"] = "wortuhr-1.0";
}

void applyState(const JsonDocument &doc) {
    bool changed = false;
    const bool hasOn = doc.containsKey("on");
    const bool on = hasOn && doc["on"].as<bool>();

    // The clock switches off by setting the brightness to 0 (Led::setState),
    // so switch on first, then change the colour, and switch off last.
    // Otherwise the colour written back below would turn it on again.
    if (hasOn && on) {
        led.setState(true);
        changed = true;
    }

    HsbColor c = G.color[Foreground];
    bool colorChanged = false;
    // Manual brightness must not fight the ambient-light control.
    if (doc.containsKey("bri") && !G.autoBrightEnabled) {
        c.B = constrain(doc["bri"].as<int>(), 1, 254) / 254.0f;
        G.color[GradientEnd].B = c.B;
        colorChanged = true;
    }
    if (doc.containsKey("xy")) {
        c = fromXy(doc["xy"][0].as<float>(), doc["xy"][1].as<float>(), c.B);
        colorChanged = true;
    } else if (doc.containsKey("ct")) {
        c = fromMired(doc["ct"].as<int>(), c.B);
        colorChanged = true;
    } else if (doc.containsKey("hue") || doc.containsKey("sat")) {
        if (doc.containsKey("hue")) {
            c.H = constrain(doc["hue"].as<long>(), 0L, 65535L) / 65535.0f;
        }
        if (doc.containsKey("sat")) {
            c.S = constrain(doc["sat"].as<int>(), 0, 254) / 254.0f;
        }
        colorChanged = true;
    }
    if (colorChanged) {
        G.color[Foreground] = c;
        changed = true;
    }

    if (hasOn && !on) {
        led.setState(false);
        changed = true;
    }
    if (!changed) {
        return;
    }
    parametersChanged = true;
    webStateChanged = true;
    colorChangedByWebsite = true; // saved at the next full minute
    sendMQTTUpdate();
}

//------------------------------------------------------------------------------
// HTTP (port 80)
//------------------------------------------------------------------------------

String descriptionXml() {
    const String ip = WiFi.localIP().toString();
    const String mac = macHex();
    return "<?xml version=\"1.0\" ?>"
           "<root xmlns=\"urn:schemas-upnp-org:device-1-0\">"
           "<specVersion><major>1</major><minor>0</minor></specVersion>"
           "<URLBase>http://" +
           ip +
           ":80/</URLBase><device>"
           "<deviceType>urn:schemas-upnp-org:device:Basic:1</deviceType>"
           "<friendlyName>Wortuhr (" +
           ip +
           ")</friendlyName>"
           "<manufacturer>Royal Philips Electronics</manufacturer>"
           "<manufacturerURL>http://www.philips.com</manufacturerURL>"
           "<modelDescription>Philips hue Personal Wireless "
           "Lighting</modelDescription>"
           "<modelName>Philips hue bridge 2012</modelName>"
           "<modelNumber>929000226503</modelNumber>"
           "<modelURL>http://www.meethue.com</modelURL>"
           "<serialNumber>" +
           mac + "</serialNumber><UDN>uuid:2f402f80-da50-11e1-9b23-" + mac +
           "</UDN><presentationURL>index.html</presentationURL>"
           "</device></root>";
}

String readBody(WiFiClient &client, int contentLength) {
    String body;
    const int wanted = contentLength > 0 ? min(contentLength, 1024) : 1024;
    const uint32_t start = millis();
    while (static_cast<int>(body.length()) < wanted && millis() - start < 300) {
        while (client.available() && static_cast<int>(body.length()) < wanted) {
            body += static_cast<char>(client.read());
        }
        if (contentLength <= 0 && body.length() > 0 && !client.available()) {
            break;
        }
        delay(1);
    }
    return body;
}

} // namespace

//------------------------------------------------------------------------------

bool handleHttp(WiFiClient &client, const String &url, int contentLength) {
    if (!enabled) {
        return false;
    }

    if (url.equals("/description.xml")) {
        reply(client, "text/xml", descriptionXml());
        return true;
    }

    if (url.startsWith("/api")) {
        DynamicJsonDocument doc(1536);
        const String idPath = "/lights/" + String(lightId());
        if (url.endsWith("/lights") || url.endsWith("/lights/")) {
            lightToJson(doc.createNestedObject(String(lightId())));
        } else if (url.indexOf(idPath) >= 0) {
            lightToJson(doc.to<JsonObject>());
        } else if (url.indexOf("/lights/") >= 0) {
            reply(client, "application/json",
                  "[{\"error\":{\"type\":3,\"description\":\"resource not "
                  "available\"}}]");
            return true;
        } else {
            JsonObject lights = doc.createNestedObject("lights");
            lightToJson(lights.createNestedObject(String(lightId())));
        }
        String out;
        serializeJson(doc, out);
        reply(client, "application/json", out);
        return true;
    }

    if (url.length() > 0) {
        return false; // a GET request for something else
    }

    // POST (pairing) or PUT (light state): the URL is not known, the body is
    const String body = readBody(client, contentLength);
    if (body.length() == 0) {
        return false;
    }
    if (body.indexOf("devicetype") >= 0) {
        reply(client, "application/json",
              String("[{\"success\":{\"username\":\"") + USER_NAME + "\"}}]");
        return true;
    }
    DynamicJsonDocument doc(512);
    if (deserializeJson(doc, body)) {
        return false;
    }
    applyState(doc);
    reply(client, "application/json",
          "[{\"success\":{\"/lights/" + String(lightId()) +
              "/state/\":true}}]");
    return true;
}

//------------------------------------------------------------------------------

void loop(bool on, const String &name) {
    enabled = on;
    // Called on every loop pass: only touch the heap when the name changed.
    if (name.length() > 0 ? !lightName.equals(name)
                          : !lightName.equals("Wortuhr")) {
        lightName = name.length() > 0 ? name : String("Wortuhr");
    }

    if (!enabled || WiFi.status() != WL_CONNECTED) {
        if (udpOpen) {
            udp.stop();
            udpOpen = false;
        }
        return;
    }
    if (!udpOpen) {
        udpOpen = udp.beginMulticast(IPAddress(239, 255, 255, 250), 1900);
        return;
    }

    const int size = udp.parsePacket();
    if (size <= 0) {
        return;
    }
    char buf[512];
    const int len = udp.read(buf, sizeof(buf) - 1);
    if (len <= 0) {
        return;
    }
    buf[len] = '\0';
    const String request(buf);
    if (request.indexOf("M-SEARCH") < 0) {
        return;
    }
    if (request.indexOf("upnp:rootdevice") < 0 &&
        request.indexOf("device:basic:1") < 0 &&
        request.indexOf("ssdp:all") < 0) {
        return;
    }

    const String mac = macHex();
    String response = "HTTP/1.1 200 OK\r\n"
                      "EXT:\r\n"
                      "CACHE-CONTROL: max-age=100\r\n"
                      "LOCATION: http://" +
                      WiFi.localIP().toString() +
                      ":80/description.xml\r\n"
                      "SERVER: FreeRTOS/6.0.5, UPnP/1.0, IpBridge/1.17.0\r\n"
                      "hue-bridgeid: " +
                      mac +
                      "\r\n"
                      "ST: urn:schemas-upnp-org:device:basic:1\r\n"
                      "USN: uuid:2f402f80-da50-11e1-9b23-" +
                      mac + "::upnp:rootdevice\r\n\r\n";
    udp.beginPacket(udp.remoteIP(), udp.remotePort());
    udp.write(reinterpret_cast<const uint8_t *>(response.c_str()),
              response.length());
    udp.endPacket();
}

} // namespace hue
} // namespace extras

#endif // EXTRAS_ENABLED
