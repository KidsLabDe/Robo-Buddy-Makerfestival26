#!/usr/bin/env python3
"""Schaltpläne der Steck-Platinchen: ToF (3x gleich) und Liniensensor.

Nutzt den Generator aus gen_sch.py, schreibt nach tof/ und linie/.

    python3 hardware/robobuddy-s3/tools/gen_sch_platinchen.py
"""
import os

import gen_sch as g

C0603 = g.C0603


def board(name, title, paper, flags, flag_at, notes, parts):
    g.PARTS.clear()
    parts()
    g.PROJECT = f'robobuddy-s3-{name}'
    g.OUTDIR = os.path.join(g.PROJ, name)
    g.TITLE = title
    g.PAPER = paper
    g.ROOT = g.uid('root', name)
    g.PWR_FLAGS = flags
    g.FLAG_AT = flag_at
    g.NOTES = notes
    os.makedirs(g.OUTDIR, exist_ok=True)
    g.build()


# --- ToF-Platinchen ---------------------------------------------------------
# Steht senkrecht hinter einem Loch in der Wand. Sensor und IR-Empfaenger
# schauen senkrecht aus der Platine heraus. Gewinkelte Stiftleiste 1,27 mm an
# der Unterkante, gesteckt in die Buchse J5/J6/J7 der Hauptplatine. XSHUT- und
# I2C-Pull-ups sitzen auf der Hauptplatine. GPIO1 (Interrupt) bleibt offen.
# Pin 1 (IR) kam spaeter dazu: Pins 2-6 liegen da, wo vorher 1-5 lagen.
def tof():
    g.part('U1', 'Sensor_Distance:VL53L0CXV0DH1', 'VL53L0X', 'Sensor_Distance:ST_VL53L1x', 'C91199',
           {'1': '3V3', '2': 'GND', '3': 'GND', '4': 'GND', '5': 'XSHUT', '6': 'GND', '7': None, '8': None,
            '9': 'I2C_SDA', '10': 'I2C_SCL', '11': '3V3', '12': 'GND'}, g.p(20, 14), ty=12.7,
           desc='ToF bis 2 m. Pinout ST: 1 AVDDVCSEL, 2 AVSSVCSEL, 3/4/6/12 GND, 5 XSHUT, 7 GPIO1, 8 DNC, '
                '9 SDA, 10 SCL, 11 AVDD')
    g.Cv('C1', '100n', '3V3', 'GND', g.p(4, 10))
    g.Cv('C2', '4.7u', '3V3', 'GND', g.p(4, 20))
    g.part('U2', 'Interface_Optical:IRM-H6xxT', 'IRM-H638T', 'OptoDevice:Everlight_IRM-H6xxT', 'C91447',
           {'1': 'GND', '2': 'GND', '3': 'IR', '4': 'VCC_IR'}, g.p(20, 30), ty=7.62,
           desc='IR-Empfaenger 38 kHz, Ausgang aktiv low mit internem Pull-up. Ladestation/Fernbedienung')
    g.Rv('R1', '100', '3V3', 'VCC_IR', g.p(8, 28), 'RC-Filter IR-Empfaenger (Datenblatt 47-220 Ohm)')
    g.Cv('C3', '4.7u', 'VCC_IR', 'GND', g.p(12, 34), 'RC-Filter IR-Empfaenger (Datenblatt >= 2,2 uF)')
    # IR-Sender (Rev 0.3): 3V3 -> 100 Ohm -> LED -> AO3400A -> GND, rund 20 mA
    # (3,3 V - Vf 1,2..1,4 V) / 100 Ohm = 19..21 mA, Datenblatt erlaubt 100 mA dauernd:
    # auch Dauer-HIGH am Gate ist zulaessig. 100 k am Gate: LED aus, solange der
    # ESP-Pin hochohmig ist oder das Modul ohne Hauptplatine steckt.
    g.part('D1', 'Device:LED', 'NTD3528I7', 'robobuddy-s3:LED_NTD3528_IR', 'C7464751',
           {'1': 'IR_LED_K', '2': 'IR_LED_A'}, g.p(56, 10), rot=90, ty=5.08,
           desc='IR-LED 940 nm, 30 Grad, nach aussen. Pad 1 = Kathode')
    g.Rv('R2', '100', '3V3', 'IR_LED_A', g.p(56, 2), 'LED-Strom ca. 20 mA')
    g.part('Q1', 'Transistor_FET:AO3400A', 'AO3400A', 'Package_TO_SOT_SMD:SOT-23', 'C20917',
           {'1': 'IR_TX_G', '2': 'GND', '3': 'IR_LED_K'}, g.p(56, 20), desc='Rds(on) 48 mOhm bei 2,5 V')
    g.Rv('R3', '100', 'IR_TX', 'IR_TX_G', g.p(46, 22), 'Gate-Serienwiderstand')
    g.Rv('R4', '100k', 'IR_TX_G', 'GND', g.p(50, 28), 'Gate-Pulldown: LED aus beim Start')
    g.Cv('C4', '4.7u', '3V3', 'GND', g.p(66, 6), 'Puffer fuer die Sendepulse')
    # Rev 0.3: Pin 1 (XSHUT vom Expander) kam auf der Pin-1-Seite dazu, Pins 2-7
    # liegen da, wo vorher 1-6 lagen. Der alte XSHUT-Pin (jetzt 7) ist IR_TX.
    g.part('J1', 'Connector:Conn_01x07_Pin', 'HAUPTPLATINE', 'Connector_PinHeader_1.27mm:PinHeader_1x07_P1.27mm_Horizontal', 'C22438193',
           {'1': 'XSHUT', '2': 'IR', '3': '3V3', '4': 'GND', '5': 'I2C_SDA', '6': 'I2C_SCL', '7': 'IR_TX'}, g.p(40, 14), ty=11.43,
           desc='Stiftleiste 1,27 mm gewinkelt, THT, in Buchse J5/J6/J7 der Hauptplatine')


# --- Linien-Platinchen ------------------------------------------------------
# Haengt unter dem Unterteil vorne, Bauteile zeigen zum Boden (ca. 3 mm Abstand).
# ITR8307/S17/TR8 (SMD, C81632) liegt normal auf der Unterseite, ohne Ausschnitt.
# IR-LEDs: 3V3 -> 100 Ohm -> LED -> IR_K, IR_K schaltet Q8 auf der Hauptplatine
# nach GND (~18 mA je LED). Fototransistor: 47 k nach 3V3, viel Licht (weiss)
# = niedrige Spannung. 1 nF fuer den ADC.
def linie():
    for i in range(3):
        n = i + 1
        x = 8 + i * 18
        g.part(f'U{n}', 'Sensor_Proximity:ITR8307', 'ITR8307', 'robobuddy-s3:Everlight_ITR8307_S17_TR8', 'C81632',
               {'1': 'IR_K', '2': f'LED_A{n}', '3': f'LINE{n}', '4': 'GND'}, g.p(x, 16), ty=7.62,
               desc='ITR8307/S17/TR8, Reflexlichtschranke. 1 K, 2 A, 3 C, 4 E')
        g.Rv(f'R{n}', '100', '3V3', f'LED_A{n}', g.p(x - 4, 6), 'IR-LED ~18 mA')
        g.R(f'R{n + 3}', '47k', '3V3', f'LINE{n}', g.p(x + 6, 6), 'C25819', 'Pull-up Fototransistor')
        g.C(f'C{n}', '1n', f'LINE{n}', 'GND', g.p(x + 6, 24), lcsc='C1588', desc='ADC-Puffer')
    g.Cv('C4', '1u', '3V3', 'GND', g.p(60, 6))
    g.part('J1', 'Connector:Conn_01x06_Pin', 'HAUPTPLATINE', 'Connector_JST:JST_SH_SM06B-SRSS-TB_1x06-1MP_P1.00mm_Horizontal',
           'C160405', {'1': '3V3', '2': 'IR_K', '3': 'LINE1', '4': 'LINE2', '5': 'LINE3', '6': 'GND'}, g.p(66, 18),
           ty=10.16, desc='JST-SH 6P, Kabel zu J9 der Hauptplatine, Pin 1 auf Pin 1')
    for i in range(2):
        g.part(f'H{i + 1}', 'Mechanical:MountingHole', 'M2', 'MountingHole:MountingHole_2.2mm_M2', '',
               {}, g.p(4 + i * 6, 34), bom=False)


if __name__ == '__main__':
    board('tof', 'MF26 RoboBuddy S3 - ToF-Platinchen', 'A5', ['3V3', 'GND', 'VCC_IR'], (4, 30),
          [(g.p(2, 5), 'VL53L0X + IR-Empfaenger + IR-Sender, 3x: vorne, links, rechts')], tof)
    board('linie', 'MF26 RoboBuddy S3 - Liniensensor', 'A4', [], (16, 34),
          [(g.p(20, 32), '3x ITR8307, Bauteile zeigen zum Boden')], linie)
