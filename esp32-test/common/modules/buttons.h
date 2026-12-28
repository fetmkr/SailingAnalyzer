#pragma once
// Debounced state. Bit zero is button 1 and bit one is button 2.
unsigned buttons_held(void);
unsigned button_presses(unsigned index);
