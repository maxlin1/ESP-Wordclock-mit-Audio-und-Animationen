/*
 * Advent Sundays: the 4th Advent is the last Sunday before 25 December.
 * Checked against the calendar for several years, including the edge cases
 * 4th Advent = 24 December (2023) and 1st Advent = 27 November (2022).
 */

#include "Extras/Advent.h"
#include "support/check.h"

#include <ctime>

namespace {

int weekday(int year, int month, int day) {
    std::tm t = {};
    t.tm_year = year - 1900;
    t.tm_mon = month - 1;
    t.tm_mday = day;
    t.tm_hour = 12;
    std::mktime(&t);
    return t.tm_wday;
}

uint8_t advent(int year, int month, int day) {
    return extras::adventSunday(month, day, weekday(year, month, day));
}

void knownDates() {
    // 2026: 29.11., 6.12., 13.12., 20.12.
    check(advent(2026, 11, 29) == 1, "2026 1st Advent");
    check(advent(2026, 12, 6) == 2, "2026 2nd Advent");
    check(advent(2026, 12, 13) == 3, "2026 3rd Advent");
    check(advent(2026, 12, 20) == 4, "2026 4th Advent");
    // 2023: 4th Advent on Christmas Eve
    check(advent(2023, 12, 3) == 1, "2023 1st Advent");
    check(advent(2023, 12, 24) == 4, "2023 4th Advent on 24.12.");
    // 2022: 1st Advent on 27.11.
    check(advent(2022, 11, 27) == 1, "2022 1st Advent on 27.11.");
    check(advent(2022, 12, 18) == 4, "2022 4th Advent");
    // 2027: 28.11. ... 19.12.
    check(advent(2027, 11, 28) == 1, "2027 1st Advent");
    check(advent(2027, 12, 19) == 4, "2027 4th Advent");
}

void noOtherDays() {
    for (int year = 2020; year <= 2040; year++) {
        int found[5] = {};
        for (int month = 1; month <= 12; month++) {
            for (int day = 1; day <= 31; day++) {
                std::tm t = {};
                t.tm_year = year - 1900;
                t.tm_mon = month - 1;
                t.tm_mday = day;
                t.tm_hour = 12;
                std::mktime(&t);
                if (t.tm_mon != month - 1) {
                    continue; // 31 April etc.
                }
                const uint8_t n = advent(year, month, day);
                check(n <= 4, "advent number in range");
                found[n]++;
                if (n == 4) {
                    check(month == 12 && day >= 18 && day <= 24,
                          "4th Advent between 18 and 24 December");
                }
            }
        }
        for (int n = 1; n <= 4; n++) {
            check(found[n] == 1, "each Advent Sunday exactly once a year");
        }
        check(advent(year, 12, 25) == 0 && advent(year, 12, 31) == 0,
              "nothing after Christmas");
    }
}

} // namespace

int main() {
    knownDates();
    noOtherDays();
    return report("advent");
}
