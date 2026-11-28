<div align="center">

<img src="assets/banner.svg" alt="Mughil R - Embedded and IoT Systems Engineer" width="100%" />

**Embedded & IoT Engineer · Coimbatore, India**
I design the board, write the firmware and own the device-side connectivity.
Looking for a full-time Embedded / IoT Engineer role.

[**Email Me**](mailto:mughilr23@gmail.com) &nbsp;|&nbsp; [**LinkedIn**](https://www.linkedin.com/in/mughil-r/) &nbsp;|&nbsp; [**GitHub**](https://github.com/MughilR23)

<img src="assets/intro.svg" alt="Introduction: Mughil R, Embedded and IoT engineer. I design the board, write the firmware and own the device-side connectivity." width="100%" />

</div>

<img src="assets/divider.svg" alt="" width="100%" />

## 01 · Engineering profile

I build **connected hardware end to end**. I start with the schematic and the PCB, write the firmware that runs on it, and make the device talk reliably to the network and the cloud. Most of my work is on **embedded controllers for field equipment**: boards that sit next to real sensors, pumps, lights and power stages, and have to keep working without anyone standing next to them.

What I care about most is **reliability in the field**. I prefer designs where a failing device is visible before a user reports it (online/offline monitoring and telemetry), where a firmware bug can be fixed remotely (OTA) instead of by a site visit, and where protection works in hardware even if the firmware has crashed.

At Carbelim (climate-tech) I designed the controller board of a photobioreactor system. The same board design, revised over time, **runs in 29 deployed units**, and **20 more units are built, tested and ready to ship** to a university lab in Canada. I am now designing its successor, an **SMD board built around an STM32G474 and an ESP32-S3**, and a **20-channel 24 V LED driver** with per-zone current telemetry.

<img src="assets/divider.svg" alt="" width="100%" />

## 02 · Skills

| Area | Skills | Level |
|---|---|---|
| **PCB & hardware design** | Schematic capture, component selection, PCB layout (KiCad), power supply design (buck regulators), MOSFET load switching, current sensing (INA226, Kelvin shunts), TVS and fuse protection, hardware E-stop paths, board bring-up and testing | Strong |
| **Microcontrollers** | STM32 (Black Pill, STM32G4 family), ESP32 / ESP32-S3 | Working |
| **Firmware** | Embedded C/C++, STM32CubeIDE, Arduino IDE, peripheral drivers (I2C, SPI, UART, ADC), sensor acquisition, OTA updates (ESP32) | Working |
| **RTOS** | FreeRTOS task and queue design (sensor acquisition and data-send tasks) | Foundational |
| **Protocols & connectivity** | MQTT, Modbus RTU over RS-485, Wi-Fi, Ethernet (W5500), 4-20 mA current loop, device online/offline monitoring | Working |
| **Cloud & data (AWS)** | IoT Core, IAM, S3, DynamoDB, Athena (storage, analysis and retrieval of device data) | Conceptual |
| **Production & test** | STM32CubeProgrammer, CLI batch programming for mass flashing, PCB functional testing | Working |
| **Tools** | KiCad, STM32CubeIDE, STM32CubeProgrammer, Arduino IDE, Python, Git | Working |

<sub>Levels are my honest self-assessment: **Strong** = I do this independently end to end, **Working** = I use it in real projects, **Foundational** = used in one project and still deepening, **Conceptual** = understood and used lightly, not yet deep hands-on.</sub>

<img src="assets/divider.svg" alt="" width="100%" />

## 03 · Reference architecture

How I structure a connected device, from sensor to stored data. My focus is the device side (everything left of the cloud box); the cloud pipeline is the standard AWS IoT path.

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
        ATH["Athena<br/>queries on S3 data"]
        IOT --> S3
        IOT --> DDB
        S3 --> ATH
    end

    GW -- "MQTT over TLS" --> IOT
    IOT -- "commands / OTA / config" --> GW
```

**Design principles I apply**

1. **Separate real-time work from connectivity.** The MCU that reads sensors should not stall because Wi-Fi dropped.
2. **Every device is observable.** Online/offline state and basic health are designed in from day one.
3. **Every device is updatable.** Without remote updates, each firmware bug becomes a site visit.
4. **Fail safe in hardware, not only in software.** Protection paths must work even if the firmware crashes.
5. **Design for production, not only for the bench.** Think about flashing 40 boards, not one.

<img src="assets/divider.svg" alt="" width="100%" />

## 04 · Firmware architecture

The structure I use for acquisition-and-publish firmware on STM32/ESP32 with FreeRTOS:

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
- Each task has one job and a defined failure behaviour.
- A watchdog supervises the tasks that matter, so a stuck task becomes a reset instead of a silent hang.
- Sensor values are range-checked before they are published.

> **Honest note:** my production FreeRTOS experience is one project with sensor-acquisition and data-send tasks. The rest of this diagram is the structure I design towards, and I am deepening priorities, stack sizing and timing analysis.

<img src="assets/divider.svg" alt="" width="100%" />

## 05 · Design decisions

Short records of *why*, because the reasoning matters more than a list of parts.

<details>
<summary><b>ADR-01 · Auto-direction RS-485 transceiver (THVD1426)</b></summary>

- **Context:** RS-485 normally needs a DE/RE control pin and timing around it.
- **Decision:** use a transceiver with automatic direction control on a plain UART (ESP32-S3 IO16/IO17).
- **Consequence:** one fewer GPIO and no direction-switching code, so fewer timing bugs. The cost is less control over bus turnaround, so Modbus timing has to be verified on the bench.
</details>

<details>
<summary><b>ADR-02 · Buck regulator (AP63201) instead of an LDO for 5 V to 3.3 V</b></summary>

- **Context:** the controller needs a 2 A 3.3 V rail from 5 V.
- **Decision:** replace an AMS1117-style linear regulator with a buck converter.
- **Consequence:** far less heat for the same current, which matters inside an enclosure. The trade-off is switching noise, so layout (loop area, feedback routing) matters.
</details>

<details>
<summary><b>ADR-03 · Per-zone current telemetry with Kelvin shunts (INA226)</b></summary>

- **Context:** a 24 V / 80 W LED system needs fault visibility, not only dimming.
- **Decision:** six power zones of four strips, each zone with its own INA226 and a 4-terminal (Kelvin) shunt, plus per-strip fuses and TVS protection.
- **Consequence:** firmware can see which zone draws abnormal current, and Kelvin sensing keeps readings accurate at small shunt values.
</details>

<details>
<summary><b>ADR-04 · Hardware E-stop path independent of firmware</b></summary>

- **Context:** if firmware hangs, the outputs must still be able to shut off.
- **Decision:** an E-stop header combined through a 74AHC1G32 OR gate into the output-enable line (OUT_EN).
- **Consequence:** shutdown works even when the MCU does not. The design must make sure the safe state is also the default state.
</details>

<details>
<summary><b>ADR-05 · Ethernet via a W5500 module, Wi-Fi alongside, no cellular</b></summary>

- **Context:** the controller needs wired connectivity next to Wi-Fi, and I considered adding a cellular modem.
- **Decision:** use a W5500 module on a 2x5 header and skip the cellular module. Sites that need mobile data use a 4G router.
- **Consequence:** faster bring-up and lower layout risk than a bare-chip Ethernet design, at the cost of some board area. The board stays simpler and cheaper.
</details>

<details>
<summary><b>ADR-06 · Through-hole v1 on ready-made modules, then SMD v2</b></summary>

- **Context:** the first board had to be built, debugged and deployed quickly.
- **Decision:** v1 is through-hole and plugs in ready-made modules (for example a Black Pill). v2 moves to SMD with an STM32G474 + ESP32-S3 architecture.
- **Consequence:** v1 reached deployment fast. v2 reduces cost and size and removes the dependence on modules.
</details>

<img src="assets/divider.svg" alt="" width="100%" />

## 06 · Selected projects

### IoT Photobioreactor Controller

> **Constraint:** one control board had to run reliably across many installations.
> **Decision:** I designed a single controller board, revised it as problems showed up, and deployed the same design everywhere. v1 is through-hole, built around ready-made MCU modules, so it could be built and debugged quickly.
> **Outcome:** **29 units deployed** and in use. **20 more units built, tested and ready to ship** to a university lab in Canada.

The board reads sensors, drives the process hardware and reports to the cloud over MQTT, with device online/offline monitoring and OTA update support. Embedded work was shared with a colleague. I own the board design, the firmware on it and the device-side connectivity.

`STM32` `ESP32` `FreeRTOS` `MQTT` `KiCad`

<!-- IMAGE: assets/photobioreactor-board.jpg -->

### 20-Channel 24 V LED Strip Controller *(in design)*

A networked dimmer for 24 V / 80 W LED strips. It switches and dims 20 channels over MQTT, and watches the power stage with per-zone current sensing and a hardware shutdown path. A single-strip bench test of the drive stage (GPIO → PN2222A → IRLZ44N, with `INVERT_OUTPUT` set in firmware) works as intended, and the full schematic is now in design review.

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

Status: schematic and review stage. PCB layout and MQTT firmware come next.
`KiCad 9` `ESP32-S3` `PCA9685` `INA226` `RS-485`

<!-- IMAGE: assets/led-controller-schematic.png -->

### Sensor Aggregator (Modbus → ESP32 gateway)

STM32 Black Pill firmware that collects **water-quality and air-quality** sensor data over Modbus RTU, and passes it to an ESP32 gateway for upload. I am adding a **4-20 mA water-level input** to the same board.
`STM32` `Modbus RTU` `RS-485` `4-20mA` `ESP32`

### Next-generation controller (STM32G474 + ESP32-S3, SMD)

The successor to the photobioreactor board: an SMD design with an STM32G474 for real-time work and an ESP32-S3 for connectivity. The schematic is mostly done and PCB layout is next. Planned: coordinated **STM32 + ESP32 OTA** (ESP32 OTA is already implemented).
`STM32G474` `ESP32-S3` `KiCad` `OTA`

<img src="assets/divider.svg" alt="" width="100%" />

## 07 · Production & test workflow

Designing the board is half the job. The other half is getting many of them working:

- PCB bring-up and functional testing of every board before it ships
- STM32 flashing with **STM32CubeProgrammer**, including **CLI batch programming** so many chips can be flashed in one go
- Device online/offline monitoring once units are in the field
- LED display / HD player configuration for installed systems

<img src="assets/divider.svg" alt="" width="100%" />

## 08 · Experience & education

| | |
|---|---|
| **Carbelim Pvt Ltd**, Coimbatore (climate-tech)<br/>Embedded & IoT Trainee, May 2026 to present | Controller board design and revisions, firmware, device-side connectivity, OTA, board testing and production flashing |
| **Carbelim Pvt Ltd**<br/>Embedded & IoT Intern, Nov 2025 to May 2026 | Began on the photobioreactor controller programme that grew into the 29-unit deployment |
| **Techuc Automation**<br/>Part-time Embedded Intern, Oct 2024 to Sep 2025 | Embedded development alongside studies |
| **SNS College of Technology**<br/>B.E. Electronics & Communication Engineering | CGPA 8.84 |

<img src="assets/divider.svg" alt="" width="100%" />

## 09 · Roadmap

- [x] Controller board v1 designed and deployed (29 units)
- [x] ESP32 OTA
- [ ] Next-gen SMD controller (STM32G474 + ESP32-S3): schematic mostly done, layout next
- [ ] 20-channel LED driver: review, layout, fabrication, firmware
- [ ] STM32 + ESP32 coordinated OTA
- [ ] Hands-on AWS IoT (fleet provisioning, device certificates)
- [ ] Deeper RTOS: priorities, stack sizing, timing analysis
- [ ] CAN bus and an oscilloscope-based debugging workflow

<img src="assets/divider.svg" alt="" width="100%" />

## 10 · Stats

<div align="center">

<img height="160" src="https://github-readme-stats.vercel.app/api?username=MughilR23&show_icons=true&theme=transparent&title_color=00F0FF&icon_color=00F0FF&text_color=9aa5a8&hide_border=true" alt="GitHub stats" />
<img height="160" src="https://github-readme-stats.vercel.app/api/top-langs/?username=MughilR23&layout=compact&theme=transparent&title_color=00F0FF&text_color=9aa5a8&hide_border=true" alt="Top languages" />

</div>

<img src="assets/divider.svg" alt="" width="100%" />

## 11 · Contact

I am looking for a **full-time Embedded / IoT Engineer** role where I can keep owning hardware, firmware and device connectivity.

[**Email Me**](mailto:mughilr23@gmail.com) &nbsp;|&nbsp; [**LinkedIn**](https://www.linkedin.com/in/mughil-r/) &nbsp;|&nbsp; [**GitHub**](https://github.com/MughilR23)

<div align="center">

`115200 baud · ready for interview`

<img src="assets/divider.svg" alt="" width="100%" />

</div>
