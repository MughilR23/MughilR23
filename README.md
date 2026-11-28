<!-- Put this file in a repo named exactly: MughilR23/MughilR23 (public). -->
<!-- Create an "assets" folder in that repo and add the images listed at the bottom of this file. -->

<div align="center">

<img src="https://capsule-render.vercel.app/api?type=waving&color=0:0B1315,100:00F0FF&height=180&section=header&text=Mughil%20R&fontColor=ffffff&fontSize=52&fontAlignY=38&desc=Embedded%20%26%20IoT%20Engineer&descAlignY=60&descSize=20" alt="banner" />

<img src="https://readme-typing-svg.demolab.com?font=JetBrains+Mono&weight=500&size=18&pause=1200&color=00F0FF&center=true&vCenter=true&width=640&lines=Designing+PCBs+in+KiCad;Writing+firmware+for+STM32+%26+ESP32;Connecting+devices+to+the+cloud+with+MQTT;115200+baud+%C2%B7+ready+for+interview" alt="typing" />

<br/>

[![LinkedIn](https://img.shields.io/badge/LinkedIn-mughil--r-0A66C2?style=for-the-badge&logo=linkedin&logoColor=white)](https://linkedin.com/in/mughil-r/)
[![Email](https://img.shields.io/badge/Email-mughilr23%40gmail.com-D14836?style=for-the-badge&logo=gmail&logoColor=white)](mailto:mughilr23@gmail.com)
[![Portfolio](https://img.shields.io/badge/Portfolio-coming%20soon-00F0FF?style=for-the-badge&logo=githubpages&logoColor=black)](https://mughilr23.github.io)

![Profile views](https://komarev.com/ghpvc/?username=MughilR23&label=Profile+views&color=00F0FF&style=flat-square)

</div>

---

## 👋 About me

I'm an **Embedded & IoT engineer** based in Coimbatore, India. I work across the whole device stack: **board design → firmware → device-side connectivity → cloud data**.

- 🔧 Designed the controller board running in **29 deployed units**, with **20 more built, tested and ready to ship** to a university lab in Canada
- 🧪 Hands-on with PCB bring-up and testing, mass chip flashing, and firmware updates over the air (OTA)
- 🚧 Currently designing a **next-gen SMD controller (STM32G474 + ESP32-S3)** and a **20-channel LED / DC actuator driver**
- 📚 Learning: deeper FreeRTOS, STM32 HAL/LL, CAN bus, and hands-on AWS IoT
- 🎯 Looking for a full-time **Embedded / IoT Engineer** role

---

## 🧰 Tech stack

**Firmware & MCUs**

![STM32](https://img.shields.io/badge/STM32-03234B?style=flat-square&logo=stmicroelectronics&logoColor=white)
![ESP32](https://img.shields.io/badge/ESP32--S3-E7352C?style=flat-square&logo=espressif&logoColor=white)
![C](https://img.shields.io/badge/C-00599C?style=flat-square&logo=c&logoColor=white)
![C++](https://img.shields.io/badge/C++-00599C?style=flat-square&logo=cplusplus&logoColor=white)
![FreeRTOS](https://img.shields.io/badge/FreeRTOS-3DDC84?style=flat-square&logoColor=black)
![Arduino](https://img.shields.io/badge/Arduino-00979D?style=flat-square&logo=arduino&logoColor=white)
![PlatformIO](https://img.shields.io/badge/PlatformIO-F5822A?style=flat-square&logo=platformio&logoColor=white)

**Hardware & PCB**

![KiCad](https://img.shields.io/badge/KiCad-314CB0?style=flat-square&logo=kicad&logoColor=white)
![SMD](https://img.shields.io/badge/SMD%20%2F%20Through--hole-555?style=flat-square)
![Power](https://img.shields.io/badge/Buck%20%2F%20MOSFET%20drivers-555?style=flat-square)

**Protocols & connectivity**

![MQTT](https://img.shields.io/badge/MQTT-660066?style=flat-square&logo=mqtt&logoColor=white)
![Modbus](https://img.shields.io/badge/Modbus%20RTU%20%2F%20RS--485-555?style=flat-square)
![I2C](https://img.shields.io/badge/I2C%20%7C%20SPI%20%7C%20UART-555?style=flat-square)
![WiFi](https://img.shields.io/badge/Wi--Fi%20%7C%20Ethernet%20(W5500)-555?style=flat-square)
![WebSocket](https://img.shields.io/badge/WebSocket-010101?style=flat-square&logo=socketdotio&logoColor=white)

**Cloud & tools**

![AWS](https://img.shields.io/badge/AWS%20IoT%20Core-FF9900?style=flat-square&logo=amazonaws&logoColor=white)
![S3](https://img.shields.io/badge/S3%20%7C%20CloudFront%20%7C%20Cognito-FF9900?style=flat-square&logo=amazons3&logoColor=white)
![DynamoDB](https://img.shields.io/badge/DynamoDB%20%7C%20Athena-4053D6?style=flat-square&logo=amazondynamodb&logoColor=white)
![Python](https://img.shields.io/badge/Python-3776AB?style=flat-square&logo=python&logoColor=white)
![Git](https://img.shields.io/badge/Git-F05032?style=flat-square&logo=git&logoColor=white)

---

## 🏗️ How I think about a connected device

```mermaid
flowchart LR
    S[Sensors<br/>4-20mA · Modbus · I2C] --> M[STM32 / ESP32-S3<br/>FreeRTOS tasks]
    M -->|MQTT over TLS| C[AWS IoT Core]
    C --> D[(S3 · DynamoDB)]
    D --> A[Athena queries]
    C --> W[Web dashboard<br/>WebSocket · CloudFront]
    W -->|commands| C
    C -->|OTA / config| M
```

---

## 🚀 Featured projects

<table>
<tr>
<td width="50%" valign="top">

### 🧬 IoT Photobioreactor Controller
Custom controller board for a photobioreactor, **deployed across 29 units**, with 20 more ready to ship.

- Through-hole v1 using ready-made MCU modules, with an SMD successor in progress
- Sensor acquisition and data publishing as separate **FreeRTOS tasks**
- Device-side connectivity to the cloud over MQTT

`STM32` `ESP32` `FreeRTOS` `MQTT` `KiCad`

<!-- <img src="assets/photobioreactor-board.jpg" width="100%" alt="Photobioreactor controller board" /> -->

</td>
<td width="50%" valign="top">

### 📡 Real-Time IoT Device Dashboard
Web dashboard where you enter a device ID and publish or subscribe to its MQTT topics through **AWS IoT Core**.

- Hosted on **S3 + CloudFront**, with **Cognito** users and IoT policies
- Live WebSocket updates
- Built with AI-assisted coding. I own the design and the integration.

`AWS IoT Core` `Cognito` `S3` `CloudFront` `WebSocket`

<!-- <img src="assets/dashboard.png" width="100%" alt="IoT dashboard screenshot" /> -->

</td>
</tr>
<tr>
<td width="50%" valign="top">

### 💡 20-Channel LED Strip Controller
24 V / 80 W dimmer over MQTT. **ESP32-S3**, 2× PCA9685, 74AHCT541 buffers, IRLZ44N MOSFET channels.

- 6 power zones, each with **INA226 current telemetry**, fuse and TVS protection
- Hardware E-stop and shutdown path
- W5500 Ethernet and RS-485 (THVD1426) alongside Wi-Fi
- Status: schematic and review stage, layout next

`KiCad 9` `ESP32-S3` `PCA9685` `INA226` `RS-485`

<!-- <img src="assets/led-controller-schematic.png" width="100%" alt="LED controller schematic" /> -->

</td>
<td width="50%" valign="top">

### 🌫️ Sensor Aggregator (Modbus ↔ ESP32 gateway)
**STM32 Black Pill** firmware that collects water and air-quality sensor data over Modbus, adds 4-20 mA level sensing, and hands data to an ESP32 gateway.

`STM32` `Modbus RTU` `RS-485` `4-20mA` `ESP32`

<!-- <img src="assets/sensor-aggregator.jpg" width="100%" alt="Sensor aggregator" /> -->

</td>
</tr>
<tr>
<td width="50%" valign="top">

### 📶 ESP32 OTA Update Flow
Over-the-air firmware updates on ESP32, with STM32 + ESP32 OTA planned next.

`ESP32` `OTA` `MQTT` `AWS IoT`

</td>
<td width="50%" valign="top">

### 🖥️ ModbusPoll Pro
Browser-based Modbus Poll dashboard for RS-485 sensors. Python WebSocket backend (pymodbus) with an HTML frontend.

`Python` `pymodbus` `WebSocket` `RS-485`

</td>
</tr>
</table>

---

## 🔬 Engineering notes (things I've actually debugged)

<details>
<summary><b>Driving a logic-level MOSFET through an inverting BJT stage</b></summary>

A GPIO → PN2222A → IRLZ44N chain inverts the signal, so the firmware needs an `INVERT_OUTPUT` flag. I validated this on the bench with a single strip before scaling the design to 20 channels.
</details>

<details>
<summary><b>RS-485 with auto-direction transceivers</b></summary>

I chose the THVD1426 so the MCU doesn't have to control DE/RE, which frees a pin and simplifies the firmware. Modbus timing still needs checking on the bench.
</details>

<details>
<summary><b>Per-zone current telemetry with Kelvin shunts</b></summary>

INA226 per zone, with 4-terminal Kelvin shunts for accurate sensing, plus per-strip fuses and TVS protection for a hardware safety net.
</details>

> 💡 *Add one more note here each time you fix something interesting. It shows your thinking, and recruiters read this part.*

---

## 📊 GitHub stats

<div align="center">

<img height="165" src="https://github-readme-stats.vercel.app/api?username=MughilR23&show_icons=true&theme=transparent&title_color=00F0FF&icon_color=00F0FF&text_color=9aa5a8&hide_border=true" alt="stats" />
<img height="165" src="https://github-readme-stats.vercel.app/api/top-langs/?username=MughilR23&layout=compact&theme=transparent&title_color=00F0FF&text_color=9aa5a8&hide_border=true" alt="top languages" />

<img src="https://github-readme-streak-stats.herokuapp.com/?user=MughilR23&theme=transparent&ring=00F0FF&fire=00F0FF&currStreakLabel=00F0FF&hide_border=true" alt="streak" />

</div>

---

## 🎯 What I'm looking for

A **full-time Embedded / IoT Engineer** role where I can keep owning boards, firmware and device connectivity, and grow into more RTOS, STM32 and production-grade IoT work.

📫 **Reach me:** [mughilr23@gmail.com](mailto:mughilr23@gmail.com) · [LinkedIn](https://linkedin.com/in/mughil-r/)

<div align="center">

<img src="https://capsule-render.vercel.app/api?type=waving&color=0:00F0FF,100:0B1315&height=100&section=footer" alt="footer" />

</div>

<!--
==================== IMAGES TO ADD (folder: assets/) ====================
1. photobioreactor-board.jpg      -> photo of the real board (check company permission)
2. dashboard.png                  -> screenshot of your IoT dashboard (hide device IDs / keys)
3. led-controller-schematic.png   -> export from KiCad (File > Plot > PNG/SVG)
4. sensor-aggregator.jpg          -> photo of the board on the bench
Then remove the <!-- --> around the matching <img> line in each project card.
Never commit AWS keys, endpoints with secrets, or client names.
=========================================================================
-->
