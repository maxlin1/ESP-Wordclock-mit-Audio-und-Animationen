#pragma once

#include <stdint.h>

namespace extras {

/*
 * Which Advent Sunday is this date? 1 ... 4, or 0 for any other day.
 *
 * The 4th Advent is the last Sunday before Christmas Day (18 ... 24
 * December), the others follow one week apart backwards, so the 1st Advent
 * falls between 27 November and 3 December.
 *
 * month 1 ... 12, day 1 ... 31, weekday 0 = Sunday (struct tm::tm_wday).
 */
inline uint8_t adventSunday(int month, int day, int weekday) {
    if (weekday != 0) {
        return 0;
    }
    int daysToDec24;
    if (month == 11) {
        daysToDec24 = (30 - day) + 24;
    } else if (month == 12 && day <= 24) {
        daysToDec24 = 24 - day;
    } else {
        return 0;
    }
    const int weeksBefore = daysToDec24 / 7;
    return weeksBefore <= 3 ? static_cast<uint8_t>(4 - weeksBefore) : 0;
}

} // namespace extras
