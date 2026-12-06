/*
 * "Zufällig" deals the transitions like a shuffled deck: every effect comes
 * once per round, and none twice in a row - not even where two rounds meet.
 */

#include "Transitions/RandomTransitionBag.h"
#include "support/check.h"

namespace {

void everyEffectOncePerRound() {
    RandomTransitionBag bag;
    for (int round = 0; round < 50; round++) {
        bool seen[RandomTransitionBag::size] = {};
        for (uint8_t i = 0; i < RandomTransitionBag::size; i++) {
            const Transition_t t = bag.next();
            check(t >= RandomTransitionBag::first &&
                      t <= RandomTransitionBag::last,
                  "pick is a real effect");
            const uint8_t index = t - RandomTransitionBag::first;
            check(!seen[index], "no effect twice in one round");
            seen[index] = true;
        }
    }
}

void neverTheSameTwiceInARow() {
    RandomTransitionBag bag;
    Transition_t previous = NO_TRANSITION;
    for (int i = 0; i < 5000; i++) {
        const Transition_t t = bag.next();
        check(t != previous, "same effect twice in a row");
        previous = t;
    }
}

} // namespace

int main() {
    everyEffectOncePerRound();
    neverTheSameTwiceInARow();
    return report("random transition");
}
