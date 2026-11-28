<div align="center">

<img src="assets/banner.svg" alt="Mughil R - Embedded and IoT Systems Engineer" width="100%" />

**Board design → firmware → device connectivity → cloud data**

[![LinkedIn](https://img.shields.io/badge/LinkedIn-mughil--r-0A66C2?style=flat-square&logo=linkedin&logoColor=white)](https://linkedin.com/in/mughil-r/)
[![Email](https://img.shields.io/badge/mughilr23%40gmail.com-D14836?style=flat-square&logo=gmail&logoColor=white)](mailto:mughilr23@gmail.com)
![Status](https://img.shields.io/badge/status-open%20to%20embedded%20%2F%20IoT%20roles-00F0FF?style=flat-square&labelColor=0B1315)
![Location](https://img.shields.io/badge/Coimbatore%2C%20India-555?style=flat-square)

</div>

<img src="assets/divider.svg" alt="" width="100%" />

## 01 · Engineering profile

I build **connected hardware end to end**: the PCB, the firmware that runs on it, the transport that carries its data, and the cloud path that stores and serves that data. My focus is **reliability in the field**. That means boards that survive real installations, firmware that can be updated remotely, and telemetry that makes a failing device visible before a user reports it.

| Layer | What I own | Typical tools |
|---|---|---|
| **Hardware** | Schematic capture, component selection, PCB layout, power design, protection, bring-up and test | KiCad, bench supply, multimeter, logic analyzer |
| **Firmware** | Peripheral drivers, RTOS task design, sensor acquisition, protocol stacks, OTA | C/C++, STM32CubeIDE, Arduino IDE, FreeRTOS |
| **Connectivity** | Wi-Fi, Ethernet, RS-485/Modbus, MQTT, device online/offline monitoring | ESP32-S3, W5500, THVD1426, MQTT |
| **Cloud** | Device messaging, storage and querying, web dashboard delivery | AWS IoT Core, S3, DynamoDB, Athena, Cognito, CloudFront |
| **Production** | Mass flashing, batch programming, board testing | STM32CubeProgrammer CLI, Python scripts |

**Scale so far:** one controller board design, revised over time, running in **29 deployed units**, with **20 further units built, tested and ready to ship**. A next-generation SMD board is in design.

<img src="assets/divider.svg" alt="" width="100%" />

## 02 · Reference architecture

The architecture I design to, from sensor to dashboard:

```mermaid
flowchart LR
    subgraph FIELD["Field / device"]
        direction TB
        SNS["Sensors<br/>4-20 mA · Modbus RTU · I2C"]
        MCU["STM32<br/>real-time acquisition"]
        GW["ESP32-S3<br/>connectivity gateway"]
        SNS --> MCU
        MCU -- "UART / framed data" --> GW
    end

    subgraph CLOUD["AWS"]
        direction TB
        IOT["IoT Core<br/>MQTT broker + policies"]
        S3[("S3<br/>raw data")]
        DDB[("DynamoDB<br/>latest state")]
        ATH["Athena<br/>ad-hoc queries on S3"]
        IOT --> S3
        IOT --> DDB
        S3 --> ATH
    end

    subgraph UI["Operator UI"]
        direction TB
        CF["CloudFront + S3<br/>static dashboard"]
        COG["Cognito<br/>auth"]
        CF --- COG
    end

    GW -- "MQTT over TLS" --> IOT
    IOT -- "commands / OTA / config" --> GW
    CF -- "WebSocket / MQTT" --> IOT
```

**Design principles I apply**

1. **Separate real-time from connectivity.** The MCU that reads sensors should not stall because Wi-Fi dropped.
2. **Every device is observable.** Online/offline state and basic health are part of the design from day one.
3. **Every device is updatable.** Without remote updates, each firmware bug becomes a site visit.
4. **Fail safe in hardware, not only in software.** Protection paths should work even if the firmware crashes.
5. **Design for production, not only for the bench.** Think about flashing 40 boards, not one.

<img src="assets/divider.svg" alt="" width="100%" />

## 03 · Firmware architecture

A typical acquisition-and-publish structure I use on STM32/ESP32 with FreeRTOS:

```mermaid
flowchart TD
    ISR["Peripheral ISR / DMA<br/>ADC · UART · I2C"] -->|"notify"| ACQ
    ACQ["Task: Sensor Acquisition<br/>sample · filter · validate"] -->|"queue"| PROC
    PROC["Task: Processing<br/>scale · alarm limits · pack"] -->|"queue"| TX
    TX["Task: Data Send<br/>MQTT / UART publish · retry"] --> NET(("Network"))
    NET -->|"commands"| CMD["Task: Command Handler"]
    CMD -->|"config / output state"| PROC
    WD["Watchdog supervisor"] -. "monitors" .-> ACQ
    WD -. "monitors" .-> TX
```

**Rules I design to**
- ISRs stay short. They signal a task and do no heavy work.
- Tasks communicate through **queues**, not shared globals.
- Each task has one job and a clear failure behaviour.
- A watchdog supervises the tasks that matter, so a stuck task becomes a reset instead of a silent hang.
- Sensor values are validated (range and plausibility) before they are published.

> Experience level: working knowledge of FreeRTOS task/queue design from a production project. I'm deepening this (priorities, stack sizing, timing analysis) and I note it honestly in interviews.

<img src="assets/divider.svg" alt="" width="100%" />

## 04 · Design decisions (ADR style)

Short records of *why*, because decisions matter more than component lists.

<details>
<summary><b>ADR-01 · Auto-direction RS-485 transceiver (THVD1426)</b></summary>

- **Context:** RS-485 normally needs a DE/RE control pin plus timing around it.
- **Decision:** use a transceiver with automatic direction control, on a plain UART (ESP32-S3 IO16/IO17).
- **Consequence:** one fewer GPIO and no direction-switching code, so fewer timing bugs. The cost is less control over bus turnaround, so I verify Modbus timing on the bench.
</details>

<details>
<summary><b>ADR-02 · Buck regulator for 5 V → 3.3 V (AP63201) instead of a linear regulator</b></summary>

- **Context:** the controller needs a 2 A 3.3 V rail from 5 V.
- **Decision:** replace an AMS1117-style LDO with a synchronous buck.
- **Consequence:** much less heat for the same current, which matters inside an enclosure. The trade-off is switching noise, so layout (loop area, feedback routing) matters.
</details>

<details>
<summary><b>ADR-03 · Per-zone current telemetry with Kelvin shunts (INA226)</b></summary>

- **Context:** a 24 V / 80 W LED system needs fault visibility, not only dimming.
- **Decision:** six power zones, each with its own INA226 and a 4-terminal (Kelvin) shunt, plus per-strip fuses and TVS protection.
- **Consequence:** the firmware can see which zone is drawing abnormal current, and Kelvin sensing keeps the reading accurate at small shunt values.
</details>

<details>
<summary><b>ADR-04 · Hardware E-stop path independent of firmware</b></summary>

- **Context:** if firmware hangs, outputs must still be able to shut off.
- **Decision:** an E-stop header combined through a 74AHC1G32 OR gate into the output-enable line (OUT_EN).
- **Consequence:** the shutdown works even when the MCU doesn't. The design must make sure the safe state is the default state.
</details>

<details>
<summary><b>ADR-05 · Ethernet via W5500 module (not a bare chip)</b></summary>

- **Context:** wired connectivity was needed alongside Wi-Fi, and the cellular option was dropped.
- **Decision:** use a W5500 module on a 2×5 header, with Wi-Fi and Ethernet running behind a 4G router.
- **Consequence:** faster bring-up and lower layout risk than a bare-chip design, at the cost of board area.
</details>

<details>
<summary><b>ADR-06 · Through-hole v1 with module-based MCU → SMD v2</b></summary>

- **Context:** the first board had to be built, debugged and deployed quickly.
- **Decision:** v1 was through-hole and plugged in ready-made modules (such as a Black Pill). v2 moves to SMD, with an STM32G474 + ESP32-S3 architecture.
- **Consequence:** v1 reached deployment fast, and v2 reduces cost and size and removes module dependence.
</details>

<img src="assets/divider.svg" alt="" width="100%" />

## 05 · Selected projects

### 🧬 IoT Photobioreactor Controller

> **Constraint:** one control board had to run reliably across many installations.
> **Decision:** I designed one controller board and revised it, then deployed the same design across units.
> **Outcome:** **29 units deployed**, and **20 more built, tested and ready to ship** to a university lab in Canada.

`STM32` `ESP32` `FreeRTOS` `MQTT` `KiCad`

<!-- IMAGE: assets/photobioreactor-board.jpg -->

### 💡 20-Channel 24 V LED Strip Controller *(in design)*

A networked dimmer for 24 V / 80 W strips. It switches and dims 20 channels over MQTT.

```mermaid
flowchart LR
    NET["Wi-Fi / Ethernet (W5500)<br/>RS-485"] --> ESP["ESP32-S3"]
    ESP -- "I2C" --> PCA["2 × PCA9685<br/>PWM"]
    PCA --> BUF["3 × 74AHCT541<br/>level buffers"]
    BUF --> FET["20 × IRLZ44N<br/>MOSFET channels"]
    FET --> Z["6 power zones<br/>INA226 + shunt + TVS + fuse"]
    ESTOP["E-stop"] --> OR["74AHC1G32 OR"]
    OR -- "OUT_EN" --> BUF
    Z -- "I2C telemetry" --> ESP
```

Status: schematic and review stage, with layout and firmware (MQTT) to follow.
`KiCad 9` `ESP32-S3` `PCA9685` `INA226` `RS-485`

<!-- IMAGE: assets/led-controller-schematic.png -->

### 🌫️ Sensor Aggregator (Modbus → ESP32 gateway)

STM32 Black Pill firmware that collects **water-quality and air-quality** sensor data over Modbus, adds a **4-20 mA level input**, and passes the data to an ESP32 gateway for upload.
`STM32` `Modbus RTU` `RS-485` `4-20mA` `ESP32`

### 📡 Real-Time Device Dashboard (AWS)

A browser dashboard: enter a device ID, then publish and subscribe to that device's MQTT topics through **AWS IoT Core**. Delivered through **CloudFront** from S3, with **Cognito** handling users and policies. Built with AI-assisted coding, with me owning the design and integration.
`AWS IoT Core` `Cognito` `S3` `CloudFront` `WebSocket`

### 🔄 OTA firmware updates

OTA implemented on ESP32. STM32 + ESP32 coordinated OTA is planned as the next step.

### 🖥️ ModbusPoll Pro

A browser-based Modbus Poll tool for RS-485 sensors. It has a Python WebSocket backend (pymodbus) and an HTML frontend.

<img src="assets/divider.svg" alt="" width="100%" />

## 06 · Production & test workflow

Not only design work, but also getting boards out the door:

- PCB bring-up and functional testing
- STM32 flashing with **STM32CubeProgrammer**, including **CLI batch programming** for flashing many chips
- Device online/offline monitoring
- LED display / HD player configuration for installed systems

<img src="assets/divider.svg" alt="" width="100%" />

## 07 · Skills matrix

| Area | Level | Notes |
|---|---|---|
| PCB design (KiCad) | **Strong** | Schematic to layout, power and protection design |
| STM32 firmware | **Working** | CubeIDE, Cube Programmer, Black Pill and G4 family |
| ESP32 firmware | **Working** | Wi-Fi, MQTT, OTA |
| FreeRTOS | **Foundational** | Task/queue design in a production project, deepening |
| Modbus / RS-485 | **Working** | Sensor polling, aggregator firmware |
| MQTT | **Working** | Topic design, device and dashboard sides |
| AWS IoT | **Conceptual → growing** | IoT Core, IAM, S3, DynamoDB, Athena, Cognito, CloudFront |
| Python | **Working** | Tooling, batch flashing, Modbus backend |

*I rate myself honestly. Better to be accurate than inflated.*

<img src="assets/divider.svg" alt="" width="100%" />

## 08 · Roadmap

- [x] Controller board v1 designed and deployed (29 units)
- [x] ESP32 OTA
- [ ] Next-gen SMD controller (STM32G474 + ESP32-S3): schematic mostly done, layout next
- [ ] 20-channel LED driver: review, layout, fabrication, firmware
- [ ] STM32 + ESP32 coordinated OTA
- [ ] Hands-on AWS IoT (fleet provisioning, device certificates)
- [ ] Deeper RTOS: priorities, stack sizing, timing analysis
- [ ] CAN bus and a proper oscilloscope-based debugging workflow

<img src="assets/divider.svg" alt="" width="100%" />

## 09 · Stats

<div align="center">

<img height="160" src="https://github-readme-stats.vercel.app/api?username=MughilR23&show_icons=true&theme=transparent&title_color=00F0FF&icon_color=00F0FF&text_color=9aa5a8&hide_border=true" alt="stats" />
<img height="160" src="https://github-readme-stats.vercel.app/api/top-langs/?username=MughilR23&layout=compact&theme=transparent&title_color=00F0FF&text_color=9aa5a8&hide_border=true" alt="languages" />

</div>

<img src="assets/divider.svg" alt="" width="100%" />

## 10 · Contact

Looking for a **full-time Embedded / IoT Engineer** role where I can own hardware, firmware and device connectivity.

📫 [mughilr23@gmail.com](mailto:mughilr23@gmail.com) · [LinkedIn](https://linkedin.com/in/mughil-r/)

<div align="center">

`115200 baud · ready for interview`

<img src="assets/divider.svg" alt="" width="100%" />

</div>
