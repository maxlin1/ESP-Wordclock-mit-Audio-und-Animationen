#pragma once

#include "Transitions/TransitionType.h"
#include <Arduino.h> // random()

/*
 * "Zufällig" used to draw each transition independently, so the same effect
 * often came twice in a row and others did not show up for an hour. This
 * deals the effects like a shuffled deck instead: every effect once per
 * round, in a new order each round, and never the same one twice in a row
 * across the boundary between two rounds.
 */
class RandomTransitionBag {
public:
    static const uint8_t first = ROLL_UP;
    static const uint8_t last = SNAKE;
    static const uint8_t size = last - first + 1;

    Transition_t next() {
        if (m_left == 0) {
            refill();
        }
        m_left--;
        m_last = m_deck[m_left];
        return m_last;
    }

private:
    Transition_t m_deck[size];
    uint8_t m_left = 0;
    Transition_t m_last = NO_TRANSITION;

    void refill() {
        for (uint8_t i = 0; i < size; i++) {
            m_deck[i] = static_cast<Transition_t>(first + i);
        }
        // Fisher-Yates
        for (uint8_t i = size - 1; i > 0; i--) {
            const uint8_t j = static_cast<uint8_t>(random(0, i + 1));
            const Transition_t tmp = m_deck[i];
            m_deck[i] = m_deck[j];
            m_deck[j] = tmp;
        }
        // The deck is dealt from the end: keep the last effect of the
        // previous round from coming straight again.
        if (m_deck[size - 1] == m_last) {
            const uint8_t j = static_cast<uint8_t>(random(0, size - 1));
            m_deck[size - 1] = m_deck[j];
            m_deck[j] = m_last;
        }
        m_left = size;
    }
};
