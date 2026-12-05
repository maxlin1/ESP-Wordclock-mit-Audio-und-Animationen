#pragma once

/*
 * Alexa without Home Assistant: the clock answers like a Philips Hue bridge
 * with one colour light, so an Echo in the same network finds it with
 * "Alexa, discover devices" and can switch it, dim it and change its colour.
 * No cloud, no account, no skill. Off by default (web page: Smart Home).
 *
 * Alexa only talks to port 80, where the clock's web page and WebSocket
 * server run; WebPageAdapter passes the requests that are not part of the web
 * page to handleHttp().
 */

#include "../ExtrasConfig.h"
#include <Arduino.h>
#include <WiFiClient.h>

namespace extras {
namespace hue {

#if EXTRAS_ENABLED

// Call in every loop(): answers the SSDP search of the Echo while enabled.
void loop(bool enabled, const String &name);

// A request on port 80. url is "" for requests other than GET (the
// WebSocket server only keeps the URL of GET requests). Returns true if the
// request was answered.
bool handleHttp(WiFiClient &client, const String &url, int contentLength);

#else

inline void loop(bool, const String &) {}
inline bool handleHttp(WiFiClient &, const String &, int) { return false; }

#endif

} // namespace hue
} // namespace extras
