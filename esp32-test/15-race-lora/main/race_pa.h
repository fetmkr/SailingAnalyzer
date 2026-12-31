#pragma once
#include <modules/SX126x/SX1262.h>

// Measured C42 839C, 922.5 MHz. Relative matches, not calibrated dBm.
// App 8 uses the separately verified replacement for the field 4/2/13.
// Other rows match 4/7/requested. Never use the command argument as dBm.
struct RacePa {
    int8_t requested;
    uint8_t duty, hp, param;
};
inline constexpr RacePa race_pa_table[] = {
    {0, 0,1,12}, {2, 0,1,19}, {4, 2,1,18}, {6, 3,1,19}, {8, 3,1,20},
    {12,3,1,21}, {16,1,2,22}, {20,3,3,22}, {22,4,6,22}
};

class RaceRadio final : public SX1262 {
  public:
    using SX1262::SX1262;
    static constexpr uint8_t ocp140 = 0x38; // 2.5 mA/LSB, SX1262 HP PA
    static constexpr int16_t ocp_error = -30002;
    uint8_t last_ocp = 0;
    const RacePa *active = nullptr;

    int16_t checkOcp() {
        last_ocp = 0;
        int16_t rc = readRegister(RADIOLIB_SX126X_REG_OCP_CONFIGURATION, &last_ocp, 1);
        if (rc) return rc;
        return last_ocp == ocp140 ? RADIOLIB_ERR_NONE : ocp_error;
    }

    // Called by RadioLib begin(), BLE changes and rollback. Do not let
    // SX126x::setOutputPower restore begin()'s saved 60 mA OCP after SetPaConfig.
    int16_t setOutputPower(int8_t requested) override {
        for (const auto &p : race_pa_table) {
            if (p.requested != requested) continue;
            active = nullptr;
            int16_t rc = setPaConfig(p.duty, RADIOLIB_SX126X_PA_CONFIG_SX1262, p.hp, 1);
            if (!rc) rc = setTxParams(p.param, RADIOLIB_SX126X_PA_RAMP_200U);
            if (!rc) rc = setCurrentLimit(140.0f);
            // RadioLib 7.7.1 writeRegister() alone cannot confirm the write.
            if (!rc) rc = checkOcp();
            if (!rc) active = &p;
            return rc;
        }
        return RADIOLIB_ERR_INVALID_OUTPUT_POWER;
    }

    int16_t checkBeforeTx() {
        return active ? checkOcp() : ocp_error;
    }
};
