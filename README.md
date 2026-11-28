<div align="center">

<img src="assets/banner.svg" width="100%" alt="Mughil R, Embedded and IoT Systems Engineer. Animated PCB banner with signals flowing into an MCU.">

<img src="assets/intro.svg" width="100%" alt="Introduction. A binary-character portrait beside a terminal that types: Mughil R, Embedded and IoT Engineer, Coimbatore, India. I design the board, write the firmware and own the device-side connectivity. My controller board runs in 29 deployed units, with 20 more built, tested and ready to ship. Looking for a full-time Embedded / IoT Engineer role.">

[mughilr23@gmail.com](mailto:mughilr23@gmail.com) &nbsp;|&nbsp; [LinkedIn](https://linkedin.com/in/mughil-r/) &nbsp;|&nbsp; [GitHub](https://github.com/MughilR23)

</div>

<img src="assets/section-profile.svg" width="100%" alt="Section 1: Engineering profile">

I am an embedded engineer at Carbelim Pvt Ltd, a climate-tech company. I joined as an intern in Nov 2025 and became a trainee in May 2026. Before that I was a part-time embedded intern at Techuc Automation (Oct 2024 to Sep 2025). I hold a B.E. in ECE from SNS College of Technology, CGPA 8.84.

My main work is a photobioreactor controller board. I designed the whole board. **29 units are deployed.** A separate batch of **20 units is built, tested and ready to ship** to Ontario Tech University, Canada. Those 20 are not deployed yet.

**Ownership, stated plainly.** Some of the embedded work was joint with a colleague. I own the board, the firmware and the device-side connectivity. The AWS cloud architecture was designed by another engineer. I understand it conceptually and can work on the storage and analysis side.

| Layer | What I do | Tools |
| --- | --- | --- |
| Hardware | Controller boards, power and protection, LED/MOSFET driving, RS-485 | KiCad |
| Firmware | STM32 and ESP32 firmware, ESP32 OTA, one FreeRTOS project | Arduino IDE, STM32CubeIDE |
| Connectivity | MQTT, Modbus, WebSocket, Wi-Fi and Ethernet | AWS IoT Core as the broker |
| Cloud (conceptual) | Read and reason about the architecture, handle storage and analysis | S3, DynamoDB, Athena |
| Production | Test, flash, batch-program and monitor units | STM32CubeProgrammer, CLI |

<img src="assets/divider.svg" width="100%" alt="">

<img src="assets/section-architecture.svg" width="100%" alt="Section 2: Reference architecture">

<img src="assets/arch-device-to-cloud.svg" width="100%" alt="Device to cloud architecture. Sensors feed an STM32 Black Pill, which feeds an ESP32 gateway. The ESP32 talks MQTT to AWS IoT Core. IoT Core writes to DynamoDB and S3, Athena queries S3, and a WebSocket dashboard on S3 and CloudFront with Cognito publishes and subscribes through IoT Core.">

Cyan flows go in (sensor reads, commands). Mint flows go out (telemetry). The white points are packets. The left zone is mine. The right zone was designed by another engineer.

**Design principles**

- **Keep the device simple and the link thin.** The STM32 reads sensors. The ESP32 owns connectivity. Each has one job.
- **MQTT through IoT Core is the only path in or out.** The dashboard uses the same broker as the devices, so there is no second control channel.
- **The dashboard is static.** It is hosted on S3 + CloudFront with a Cognito user and policies. It has no server of its own.
- **Be honest about the dashboard.** I built it with AI help. It lets a user enter a device ID, then publish and subscribe to that device's MQTT topics.
- **Open item:** [ADD: publish interval in seconds] and [ADD: topic naming scheme].

<img src="assets/divider.svg" width="100%" alt="">

<img src="assets/section-firmware.svg" width="100%" alt="Section 3: Firmware architecture">

<img src="assets/arch-firmware-tasks.svg" width="100%" alt="Firmware architecture. A sensor acquisition task writes into a queue. A data sending task reads the queue and publishes over MQTT. A FreeRTOS scheduler runs both tasks. ESP32 OTA is implemented. STM32 plus ESP32 OTA is planned.">

My FreeRTOS experience is slight. It comes from one project with two tasks: sensor acquisition and data sending. I also have light STM32CubeIDE experience and I use the Arduino IDE. The timeline above is an illustration of how the two tasks interleave. It is not a measurement.

**Design rules I follow**

1. **One task, one job.** Acquisition does not know about the network. Sending does not know about the sensors.
2. **A queue sits between them.** A slow link must not stall sampling.
3. **OTA is a first-class path.** ESP32 OTA is implemented. STM32 + ESP32 OTA is planned.
4. **Safety does not depend on firmware.** In the LED controller the E-stop is a hardware path (see ADR-002).
5. **Open items:** [ADD: queue depth and item size], [ADD: task priorities and stack sizes], [ADD: OTA partition scheme].

<img src="assets/divider.svg" width="100%" alt="">

<img src="assets/section-decisions.svg" width="100%" alt="Section 4: Design decisions">

Each record states the context, the decision and the consequence. The consequence includes the cost.

<details>
<summary><b>ADR-001.</b> Through-hole board v1 with plug-in modules</summary>

**Context.** The photobioreactor controller had to be built, tested and deployed in volume, with fast turnaround.
**Decision.** Board v1 is through-hole and plugs in ready-made modules, such as a Black Pill, instead of placing a bare MCU.
**Consequence.** Assembly and rework are easier, and a bad module can be swapped. The cost is board size and a higher parts cost per unit. One design was revised along the way. It is not forty different boards.
</details>

<details>
<summary><b>ADR-002.</b> Hardware E-stop through an OR gate into OUT_EN</summary>

**Context.** The LED controller switches 24 V / 80 W strips. A firmware hang must not keep outputs on.
**Decision.** The E-stop goes through a 74AHC1G32 OR gate into OUT_EN, which drives the output enable of the 74AHCT541 buffers.
**Consequence.** Outputs can be disabled with no firmware involved. The cost is one more part and one more net to verify at test. [CONFIRM: what the second OR input is.]
</details>

<details>
<summary><b>ADR-003.</b> Wi-Fi + Ethernet behind a 4G router, no on-board cellular</summary>

**Context.** The LED controller needs an uplink. An earlier plan had cellular on the board.
**Decision.** I dropped cellular. The board has Wi-Fi (ESP32-S3) and a W5500 Ethernet module on a 2x5 header. A 4G router provides the uplink where needed.
**Consequence.** The board is simpler and has no modem to certify or provision. The cost is an extra box on site when there is no wired network.
</details>

<details>
<summary><b>ADR-004.</b> AP63201 buck instead of the AMS1117</summary>

**Context.** The 3.3 V rail is fed from 5 V and has to supply up to 2 A.
**Decision.** I use an AP63201 buck converter in place of the AMS1117 linear regulator.
**Consequence.** A linear regulator turns the whole 5 V to 3.3 V drop into heat, and that grows with load current. A buck converter removes that. The cost is switching noise and a layout that has to be done carefully.
</details>

<details>
<summary><b>ADR-005.</b> RS-485 with an auto-direction transceiver</summary>

**Context.** The board talks Modbus over RS-485 on IO16/IO17.
**Decision.** I use a THVD1426, which switches direction automatically.
**Consequence.** No GPIO or firmware timing is spent on driver-enable. The cost is less control over the turnaround timing.
</details>

<details>
<summary><b>ADR-006.</b> Per-zone current sensing with a Kelvin shunt</summary>

**Context.** Six power zones share the 24 V supply. A fault in one zone has to be visible and contained.
**Decision.** Each zone gets an INA226, a 4-terminal Kelvin shunt, a TVS and fuses.
**Consequence.** I can read current per zone and the shunt reading is not skewed by trace resistance. The cost is board area and more parts per zone. [CONFIRM: 6 zones against 20 channels, see the open list.]
</details>

<details>
<summary><b>ADR-007.</b> Split the next version into STM32G474 + ESP32-S3</summary>

**Context.** The next photobioreactor version moves to SMD.
**Decision.** An STM32G474 handles control and I/O. An ESP32-S3 handles connectivity.
**Consequence.** Each chip does what it is good at. The cost is two firmware images and an update path for both, which is why STM32 + ESP32 OTA is on the roadmap. Schematic is mostly done and layout is pending.
</details>

<details>
<summary><b>ADR-008.</b> A static dashboard on S3 + CloudFront with Cognito</summary>

**Context.** I needed a way to publish and subscribe to a device's MQTT topics from a browser.
**Decision.** A static page on S3 + CloudFront talks WebSocket MQTT to AWS IoT Core. A Cognito user and policies control access.
**Consequence.** There is no server to run. The cost is that access control lives in IoT policies that I only know conceptually, and the code was written with AI help, so it needs a careful review before wider use.
</details>

<img src="assets/divider.svg" width="100%" alt="">

<img src="assets/section-projects.svg" width="100%" alt="Section 5: Selected projects">

<table>
<tr>
<td width="50%"><img src="assets/card-photobioreactor.svg" alt="Project card: Photobioreactor controller. 29 units deployed. 20 more built, tested and ready to ship to Ontario Tech University, Canada."></td>
<td width="50%"><img src="assets/card-led-controller.svg" alt="Project card: 20-channel LED controller, in design. ESP32-S3, two PCA9685, hardware E-stop, six power zones."></td>
</tr>
<tr>
<td width="50%"><img src="assets/card-sensor-aggregator.svg" alt="Project card: Sensor aggregator. STM32 Black Pill firmware for water and air quality over Modbus with an ESP32 gateway."></td>
<td width="50%"><img src="assets/card-mqtt-dashboard.svg" alt="Project card: Real-time MQTT dashboard on S3 and CloudFront with Cognito."></td>
</tr>
<tr>
<td width="50%"><img src="assets/card-modbuspoll-pro.svg" alt="Project card: ModbusPoll Pro, a browser-based Modbus poll tool with a Python WebSocket backend."></td>
<td width="50%" valign="top">

**Also:** KiCad PCB layout work on `PRO15_SENSOR_CONVERTER`.

Board photos and schematics are not published here. [ADD: image placeholder, a clean render or bench photo with no client branding]

</td>
</tr>
</table>

### Photobioreactor controller: constraint, decision, outcome

| | |
| --- | --- |
| **Constraint** | Units are built in volume and run in the field. The board must be easy to build, test and rework. [ADD: what the controller regulates] |
| **Decision** | I designed the whole board as through-hole v1 with plug-in modules such as a Black Pill. One design was revised. |
| **Outcome** | **29 units deployed.** **20 more units built, tested and ready to ship** to Ontario Tech University, Canada. They are not deployed. The next version is SMD (STM32G474 + ESP32-S3), with the schematic mostly done and layout pending. |

### 20-channel LED strip controller (in design)

<img src="assets/arch-led-controller.svg" width="100%" alt="Block diagram of the 20 channel LED controller: ESP32-S3, two PCA9685, three 74AHCT541 buffers, twenty IRLZ44N MOSFETs, six power zones with INA226, hardware E-stop through an OR gate, W5500 Ethernet, RS-485 and NTC inputs.">

Parts: ESP32-S3-WROOM-1, 2x PCA9685, 3x 74AHCT541, 20x IRLZ44N, per-zone INA226 with a 4-terminal Kelvin shunt, TVS and fuses, a 74AHC1G32 for the E-stop path, a W5500 Ethernet module, a THVD1426 on IO16/IO17, an AP63201 buck for 3.3 V at 2 A, and two NTC inputs.

A single-strip bench test of GPIO4 > PN2222A > IRLZ44N works with `INVERT_OUTPUT` set to true. Status: schematic and review. Layout and MQTT firmware follow.

<img src="assets/divider.svg" width="100%" alt="">

<img src="assets/section-production.svg" width="100%" alt="Section 6: Production and test workflow">

<img src="assets/arch-production-flow.svg" width="100%" alt="Production workflow: PCB test, STM32 flashing with CubeProgrammer, CLI batch flashing, online and offline monitoring, LED display and HD player configuration.">

| Step | What I do |
| --- | --- |
| PCB testing | Test boards before they ship. [ADD: the checks you run] |
| Flashing | STM32 flashing with STM32CubeProgrammer |
| Batch programming | CLI batch programming for mass flashing. [ADD: time per unit or per batch] |
| Monitoring | Device online / offline monitoring |
| Display setup | LED display and HD player configuration |

<img src="assets/divider.svg" width="100%" alt="">

<img src="assets/section-skills.svg" width="100%" alt="Section 7: Skills matrix">

<img src="assets/skills.svg" width="100%" alt="Skills matrix in five layers with a level on each skill: Strong, Working, Foundational or Conceptual.">

| Area | Skill | Level |
| --- | --- | --- |
| Hardware | Schematic and PCB design (KiCad) | Strong |
| Hardware | Power stage, protection, MOSFET driving, RS-485 | Working |
| Firmware | Arduino IDE / ESP32, ESP32 OTA | Working |
| Firmware | STM32CubeIDE, FreeRTOS (one project) | Foundational |
| Connectivity | MQTT, Modbus, WebSocket | Working |
| Connectivity | Wi-Fi + Ethernet (W5500, in design) | Foundational |
| Cloud | DynamoDB, S3, Athena (storage and analysis side) | Foundational |
| Cloud | AWS IoT Core, IAM, Cognito, CloudFront | Conceptual |
| Production | PCB testing, STM32 flashing, CLI batch programming | Strong |
| Production | Online / offline monitoring, LED display / HD player setup | Working |

<img src="assets/divider.svg" width="100%" alt="">

<img src="assets/section-roadmap.svg" width="100%" alt="Section 8: Roadmap">

- [x] Photobioreactor controller board v1, 29 units deployed
- [x] ESP32 OTA
- [x] Real-time MQTT dashboard (AI-assisted)
- [ ] 4-20 mA water-level input on the sensor aggregator
- [ ] LED controller: layout, then MQTT firmware
- [ ] Photobioreactor v2 (SMD, STM32G474 + ESP32-S3): finish schematic, then layout
- [ ] STM32 + ESP32 OTA
- [ ] Learn CAN
- [ ] Build a scope-based debug workflow
- [ ] Deeper hands-on time with AWS IoT Core and IAM

<img src="assets/divider.svg" width="100%" alt="">

<img src="assets/section-stats.svg" width="100%" alt="Section 9: GitHub stats">

<div align="center">

<img height="170" alt="GitHub stats for MughilR23" src="https://github-readme-stats.vercel.app/api?username=MughilR23&amp;show_icons=true&amp;hide_border=false&amp;bg_color=0B1315&amp;title_color=00F0FF&amp;text_color=9FB8BD&amp;icon_color=7CFFB2&amp;border_color=17353b">
<img height="170" alt="Top languages for MughilR23" src="https://github-readme-stats.vercel.app/api/top-langs/?username=MughilR23&amp;layout=compact&amp;hide_border=false&amp;bg_color=0B1315&amp;title_color=00F0FF&amp;text_color=9FB8BD&amp;border_color=17353b">

</div>

<img src="assets/divider.svg" width="100%" alt="">

<img src="assets/section-contact.svg" width="100%" alt="Section 10: Contact">

I am looking for a full-time Embedded / IoT Engineer role.

- Email: [mughilr23@gmail.com](mailto:mughilr23@gmail.com)
- LinkedIn: [linkedin.com/in/mughil-r](https://linkedin.com/in/mughil-r/)
- GitHub: [MughilR23](https://github.com/MughilR23)

<div align="center">

<img src="assets/divider.svg" width="100%" alt="">

<sub>Built on a PCB. Every animated line in this page is a trace.</sub>

</div>
