#!/usr/bin/env python3
"""Erzeugt robobuddy-s3.kicad_sch aus der Teileliste unten.

Jeder Pin hängt über ein lokales Label am Pinende an seinem Netz, die Netzliste
steht also allein in PARTS. Der Generator selbst ist der vom Powerboard.

    python3 hardware/robobuddy-s3/tools/gen_lib.py
    python3 hardware/robobuddy-s3/tools/gen_sch.py
    kicad-cli sch erc hardware/robobuddy-s3/robobuddy-s3.kicad_sch
"""
import os
import sys
import uuid

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)
sys.path.append(os.path.join(PROJ, '..', 'powerboard', 'tools'))   # only for sexp.py; local modules first

from sexp import Sym, dump, find, find1, parse  # noqa: E402

KICAD_SYMS = '/usr/share/kicad/symbols'
PROJECT = 'robobuddy-s3'
TITLE = 'MF26 RoboBuddy S3'
REV = '0.3'
PAPER = 'A2'
OUTDIR = PROJ  # Platinchen setzen das um, siehe gen_sch_platinchen.py
LIBNAME = 'robobuddy-s3'
NS = uuid.UUID('9d3c2b6e-1f4a-4c8e-b1a7-3e5f26b0c0d1')


def uid(*key):
    return str(uuid.uuid5(NS, '/'.join(map(str, key))))


ROOT = uid('root')

# ------------------------------------------------------------------- parts --
R0603 = 'Resistor_SMD:R_0603_1608Metric'
C0603 = 'Capacitor_SMD:C_0603_1608Metric'
C0805 = 'Capacitor_SMD:C_0805_2012Metric'
SOT23 = 'Package_TO_SOT_SMD:SOT-23'
SC70_6 = 'Package_TO_SOT_SMD:SOT-363_SC-70-6'

PARTS = []


def part(ref, lib, value, fp, lcsc, pins, at, rot=0, bom=True, desc='', ty=6.35):
    PARTS.append(dict(ref=ref, lib=lib, value=value, fp=fp, lcsc=lcsc, pins=pins,
                      at=at, rot=rot, kit=False, bom=bom, desc=desc, ty=ty))


def R(ref, value, a, b, at, lcsc='', desc=''):
    part(ref, 'Device:R_Small', value, R0603, lcsc, {'1': a, '2': b}, at, desc=desc)


def C(ref, value, a, b, at, fp=C0603, lcsc='', desc=''):
    part(ref, 'Device:C_Small', value, fp, lcsc, {'1': a, '2': b}, at, desc=desc)


LCSC = {'22': 'C23345', '100n': 'C14663', '1u': 'C15849', '4.7u': 'C1779', '10u': 'C15850', '22u': 'C45783',
        '220': 'C22962', '1k': 'C21190', '2.2k': 'C4190', '5.1k': 'C23186', '10k': 'C25804',
        '100k': 'C25803', '1M': 'C22935', '100': 'C22775', '750k': 'C23240', '220p': 'C1603', '470': 'C23179'}


def Rv(ref, value, a, b, at, desc=''):
    R(ref, value, a, b, at, LCSC[value], desc)


def Cv(ref, value, a, b, at, desc=''):
    C(ref, value, a, b, at, fp=C0805 if value in ('4.7u', '10u', '22u') else C0603, lcsc=LCSC[value], desc=desc)


G = 2.54


def p(x, y):
    return (round((x + 4) * G, 2), round((y + 2) * G, 2))


# --- Akku, Verpolschutz, Zellschutz (wie Powerboard Rev 0.2) --------------
part('J1', 'Connector:Conn_01x02_Pin', 'BAT JST-PH 2P', 'Connector_JST:JST_PH_S2B-PH-SM4-TB_1x02-1MP_P2.00mm_Horizontal',
     'C54582899', {'1': 'J_BATP', '2': 'BATN'}, p(6, 14),
     desc='Akku, JST-PH SMD liegend (XY-S2B-PH-SM4-TB, JST-Original nicht lieferbar). Pin 1 = +')
for ref, y in [('Q1', 10), ('Q7', 20)]:
    part(ref, 'Transistor_FET:AO3401A', 'AO3401A', SOT23, 'C15127',
         {'1': 'Q1_G', '2': 'BAT_CELL', '3': 'J_BATP'}, p(18, y), desc='Verpolschutz, parallel')
Rv('R1', '100k', 'Q1_G', 'BAT_CELL', p(12, 26), 'Q1/Q7 sperren ohne positive Zellspannung')
part('Q10', 'Transistor_FET:BSS138', 'BSS138', SOT23, 'C52895',
     {'1': 'J_BATP', '2': 'BATN', '3': 'Q1_G'}, p(26, 19), desc='Gatefreigabe durch positive Zellspannung')
Rv('R35', '1M', 'J_BATP', 'BATN', p(25, 27), 'Definierter Pegel bei abgezogenem Akku')

part('U2', 'Battery_Management:DW01A', 'DW01A', 'Package_TO_SOT_SMD:SOT-23-6', 'C2927799',
     {'1': 'DW_OD', '2': 'DW_CS', '3': 'DW_OC', '4': None, '5': 'DW_VDD', '6': 'BATN'}, p(14, 40), ty=8.89)
Rv('R2', '100', 'BAT_CELL', 'DW_VDD', p(4, 36), 'DW01 VDD-Filter')
Cv('C1', '100n', 'DW_VDD', 'BATN', p(4, 44))
Rv('R3', '1k', 'DW_CS', 'GND', p(24, 42), 'DW01 CS')
for ref, x in [('Q2', 8), ('Q6', 20)]:
    part(ref, 'robobuddy-s3:FS8205A', 'FS8205A', 'Package_TO_SOT_SMD:SOT-23-6', 'C908265',
         {'1': 'BATN', '2': 'FET_D', '3': 'GND', '4': 'DW_OC', '5': 'FET_D', '6': 'DW_OD'}, p(x, 54),
         desc='S1 = Zellminus, S2 = GND (PACK-), zwei parallel', ty=10.16)

# --- Strom- und Spannungsmessung ------------------------------------------
part('R15', 'Device:R_Shunt', '10m', 'robobuddy-s3:R_1206_3216Metric_Kelvin', 'C105362',
     {'1': 'BAT_CELL', '2': 'SENSE_P', '3': 'SENSE_N', '4': 'BAT+'}, p(34, 14),
     desc='Shunt 10 mOhm 1 W, 1206, Messpads 2/3', ty=7.62)
part('U5', 'Sensor_Energy:INA226', 'INA226', 'Package_SO:TSSOP-10_3x3mm_P0.5mm', 'C49851',
     {'1': '3V3', '2': '3V3', '3': None, '4': 'I2C_SDA', '5': 'I2C_SCL', '6': '3V3', '7': 'GND',
      '8': 'SENSE_N', '9': 'SENSE_N', '10': 'SENSE_P'}, p(46, 16),
     desc='Strom + Akkuspannung, I2C 0x45 (A0 = A1 = VS)', ty=15.24)
Cv('C15', '100n', '3V3', 'GND', p(56, 8))

# --- Lader: nur aus USB-VBUS ----------------------------------------------
part('U1', 'Battery_Management:TP4056-42-ESOP8', 'TP4056', 'Package_SO:SOIC-8-1EP_3.9x4.9mm_P1.27mm_EP2.41x3.3mm',
     'C16581', {'1': 'GND', '2': 'PROG', '3': 'GND', '4': 'VBUS', '5': 'BAT+', '6': None, '7': 'CHRG_N',
                '8': 'VBUS', '9': 'GND'}, p(76, 16),
     desc='Einziger Weg von USB in den Akku. TEMP an GND = kein NTC, CE an VCC', ty=15.24)
Rv('R4', '5.1k', 'PROG', 'GND', p(88, 22), 'Ladestrom 1100 V / 5,1 k = ca. 216 mA (C16581)')
Cv('C2', '4.7u', 'VBUS', 'GND', p(68, 8))
Cv('C3', '4.7u', 'BAT+', 'GND', p(90, 8))
Rv('R5', '1k', 'VBUS', 'LED_A', p(62, 14), 'Lade-LED aus VBUS: leuchtet auch bei Schalter AUS')
part('D1', 'Device:LED_Small', 'rot', 'LED_SMD:LED_0603_1608Metric', 'C2286',
     {'1': 'CHRG_N', '2': 'LED_A'}, p(62, 22), rot=90, desc='Lade-LED, leuchtet nur beim Laden')

# --- USB-C ----------------------------------------------------------------
part('J8', 'Connector:USB_C_Receptacle_USB2.0_16P', 'USB-C', 'Connector_USB:USB_C_Receptacle_HRO_TYPE-C-31-M-12',
     'C165948', {'A1': 'GND', 'B1': 'GND', 'A12': 'GND', 'B12': 'GND', 'SH': 'GND',
                 'A4': 'VBUS', 'A9': 'VBUS', 'B4': 'VBUS', 'B9': 'VBUS',
                 'A5': 'CC1', 'B5': 'CC2', 'A6': 'USB_DP', 'B6': 'USB_DP', 'A7': 'USB_DN', 'B7': 'USB_DN',
                 'A8': None, 'B8': None}, p(108, 21), ty=27.94, desc='Laden und Programmieren')
Rv('R6', '5.1k', 'CC1', 'GND', p(127, 30), 'CC Pull-down, 5 V von jedem Netzteil')
Rv('R9', '5.1k', 'CC2', 'GND', p(133, 30))
part('U11', 'Power_Protection:USBLC6-2SC6', 'USBLC6-2SC6', 'Package_TO_SOT_SMD:SOT-23-6', 'C7519',
     {'1': 'USB_DP', '6': 'USB_DP', '3': 'USB_DN', '4': 'USB_DN', '2': 'GND', '5': 'VBUS'}, p(130, 16),
     desc='ESD-Schutz D+/D-', ty=8.89)

Rv('R31', '22', 'USB_DN', 'MCU_DN', p(104, 39), 'USB D- am ESP')
Rv('R32', '22', 'USB_DP', 'MCU_DP', p(117, 39), 'USB D+ am ESP')
# VBUS sperrt den Boost auch ohne Firmware. Kein 5-V-Pegel am ESP.
Rv('R33', '1k', 'DRIVE_REQ', 'SERVO_EN', p(102, 48))
Rv('R34', '100k', 'VBUS', 'GND', p(110, 48))
for ref, drain, x in [('Q11', 'SERVO_EN', 118), ('Q12', 'USB_N', 130)]:
    part(ref, 'Transistor_FET:2N7002', '2N7002', SOT23, 'C8545',
         {'1': 'VBUS', '2': 'GND', '3': drain}, p(x, 48), desc='USB steckt = Drain low')
Rv('R36', '10k', '3V3', 'USB_N', p(138, 48))

# --- Power Path + Ein/Aus -------------------------------------------------
# Fehler der ersten Charge: CE der LM66100 lag auf GND, damit sperrt sie nicht
# rueckwaerts; USB lud den Akku ueber VSYS -> LM66100 -> Body-Diode des Schalt-
# FETs ungeregelt am TP4056 vorbei, auch bei Schalter AUS. Hier:
#  * beide LM66100 mit CE an VOUT = ideale Dioden, sperren rueckwaerts,
#  * der Schalter-FET Q5 sitzt HINTER dem Zusammenfuehren (VSYS_IN -> VSYS),
#    seine Body-Diode zeigt von VSYS weg und fuehrt nie zum Akku,
#  * der Lader haengt nur an VBUS. Einziger Weg USB -> Akku ist der TP4056.
part('U7', 'robobuddy-s3:LM66100_ORing', 'LM66100', SC70_6, 'C2869734',
     {'1': 'VBUS', '2': 'GND', '3': 'VSYS_IN', '4': None, '5': None, '6': 'VSYS_IN'}, p(44, 70),
     desc='Ideale Diode USB -> VSYS_IN, CE an VOUT = Rueckstromsperre', ty=8.89)
part('U3', 'Power_Management:LM66100DCK', 'LM66100', SC70_6, 'C2869734',
     {'1': 'BAT+', '2': 'GND', '3': 'VSYS_IN', '4': None, '5': None, '6': 'VSYS_IN'}, p(44, 84),
     desc='Ideale Diode Akku -> VSYS_IN, CE an VOUT = Rueckstromsperre (Fix Rev 0.2)', ty=8.89)
Cv('C4', '100n', 'VSYS_IN', 'GND', p(54, 76))
part('Q5', 'Transistor_FET:AO3401A', 'AO3401A', SOT23, 'C15127',
     {'1': 'SW_GATE', '2': 'VSYS_IN', '3': 'VSYS'}, p(66, 78), desc='Ein/Aus fuer alles ausser Lader und Servo-Boost')
Rv('R7', '1M', 'SW_GATE', 'VSYS_IN', p(60, 70), 'Q5 aus, solange SW1 offen')
part('SW1', 'Switch:SW_SPDT', 'EIN/AUS', 'Button_Switch_SMD:SW_SPDT_Shouhan_MSK12C02', 'C431540',
     {'1': 'GND', '2': 'SW_GATE', '3': None}, p(58, 88), desc='Schiebeschalter MSK12C02, SMD, Hebel zur Seite')
Cv('C5', '10u', 'VSYS', 'GND', p(74, 84))
part('U12', 'robobuddy-s3:TLV75733PDYD', 'TLV75733PDYDR', 'robobuddy-s3:TI_DYD0005A', 'C22399950',
     {'1': 'VSYS', '2': 'GND', '3': 'VSYS', '4': None, '5': '3V3'}, p(86, 78), ty=7.62,
     desc='3,3 V, SOT-23 DYD mit Thermal Pad an GND. Verlustleistung bei USB messen.')
Cv('C16', '10u', '3V3', 'GND', p(98, 84))

# --- Servo-Schiene 5 V (wie Powerboard) -----------------------------------
part('U6', 'robobuddy-s3:TPS61023', 'TPS61023', 'Package_TO_SOT_SMD:SOT-563', 'C919459',
     {'1': 'BOOST_FB', '2': 'SERVO_EN', '3': 'BAT+', '4': 'GND', '5': 'BOOST_SW', '6': 'V5_SERVO'},
     p(18, 76), desc='EN low = Ausgang vom Akku getrennt', ty=8.89)
part('L1', 'Device:L_Small', '1u', 'Inductor_SMD:L_Sunlord_MWSA0402S', 'C408332',
     {'1': 'BAT+', '2': 'BOOST_SW'}, p(18, 66), rot=90, desc='1 uH, 7 A Saettigung')
Cv('C10', '22u', 'BAT+', 'GND', p(6, 70))
Rv('R10', '100k', 'SERVO_EN', 'GND', p(6, 80), 'Servos aus beim Booten und bei Schalter AUS')
Rv('R8', '750k', 'V5_SERVO', 'BOOST_FB', p(30, 72), '0,595 V x (1 + 750k/100k) = 5,06 V')
Cv('C7', '220p', 'V5_SERVO', 'BOOST_FB', p(34, 72), 'Feedforward')
Rv('R11', '100k', 'BOOST_FB', 'GND', p(30, 82))
for i in range(4):
    Cv(f'C{11 + i}', '22u', 'V5_SERVO', 'GND', p(6 + i * 6, 94))

for i, (ref, net, rref) in enumerate([('J2', 'SERVO_L', 'R13'), ('J3', 'SERVO_R', 'R14')]):
    part(ref, 'Connector:Conn_01x03_Pin', f'SERVO {"LR"[i]}',
         'Connector_PinHeader_2.54mm:PinHeader_1x03_P2.54mm_Vertical', 'C2937625',
         {'1': f'{net}_S', '2': 'V5_SERVO', '3': 'GND'}, p(78 + i * 14, 98), desc='S + -, 5 V. THT, bestueckt JLC')
    Rv(rref, '220', net, f'{net}_S', p(84 + i * 14, 92))

# --- ESP32-S3-MINI-1 ------------------------------------------------------
# Pins chosen for the layout: the module sits at the rear, its three pad rows
# each serve the parts on their side (front row: display in connector order).
# Rev 0.3: XSHUT der drei Steckplatinen ueber U13 (PCA9536), XSHUT unten bleibt an
# IO47 (Leitung zu U8 wie bisher). IO18/IO37 behalten ihre Leitung zur Buchse (jetzt
# IR-Sender), IO34 sendet rechts. Touch an IO1/IO3 (Touch-Kanaele 1 und 3), dafuer
# liest IO26 den rechten IR-Empfaenger. IO3 ist Strapping-Pin nur bei gebrannter
# JTAG-eFuse.
ESP = {'1': 'GND', '2': 'GND', '3': '3V3', '4': 'BOOT', '5': 'TOUCH_L', '6': 'SERVO_R', '7': 'TOUCH_R',
       '8': 'BUZZER', '9': 'MIC_CLK', '10': 'MIC_DATA', '11': 'LINE_IR_EN', '12': 'LINE1', '13': 'LINE2',
       '14': 'LINE3', '15': 'I2C_SDA', '16': 'I2C_SCL', '17': 'TFT_SCK', '18': 'TFT_MOSI',
       '19': 'TFT_DC', '20': 'TFT_CS', '21': 'TFT_RST', '22': 'IR_TX_V', '23': 'MCU_DN', '24': 'MCU_DP',
       '25': 'IMU_INT', '26': 'IR_R', '27': 'XSHUT_U', '28': 'TOF_INT', '29': 'IR_TX_R', '30': 'USB_N',
       '31': 'SERVO_L', '32': 'DRIVE_REQ', '33': 'IR_TX_L', '34': 'LED_R', '35': 'LED_G', '36': 'LED_B', '37': 'IR_L',
       '38': 'IR_V', '39': 'UART_TX', '40': 'UART_RX', '41': None, '42': 'GND', '43': 'GND', '44': None,
       '45': 'EN'}
ESP.update({str(n): 'GND' for n in range(46, 66)})
part('U4', 'RF_Module:ESP32-S3-MINI-1', 'ESP32-S3-MINI-1-N8', 'RF_Module:ESP32-S2-MINI-1', 'C2913206',
     ESP, p(160, 40), ty=33.02, desc='8 MB Flash, kein PSRAM. Antenne an die Platinenkante, darunter kein Kupfer')
Cv('C17', '10u', '3V3', 'GND', p(150, 12))
Cv('C18', '100n', '3V3', 'GND', p(156, 12))
Rv('R12', '10k', '3V3', 'EN', p(126, 56), 'EN Pull-up')
Cv('C19', '1u', 'EN', 'GND', p(130, 56), 'EN Verzoegerung')
part('SW2', 'Switch:SW_Push', 'RESET', 'robobuddy-s3:SW_TS-1187A', 'C318884',
     {'1': 'EN', '2': 'GND'}, p(128, 64), desc='Taster 5,1 x 5,1 SMD')
Rv('R16', '10k', '3V3', 'BOOT', p(126, 72), 'IO0 Pull-up')
part('SW3', 'Switch:SW_Push', 'BOOT', 'robobuddy-s3:SW_TS-1187A', 'C318884',
     {'1': 'BOOT', '2': 'GND'}, p(128, 80), desc='Taster 5,1 x 5,1 SMD')

# --- I2C ------------------------------------------------------------------
Rv('R17', '2.2k', '3V3', 'I2C_SDA', p(190, 8), 'Pull-up SDA (INA226, IMU, 4x ToF)')
Rv('R18', '2.2k', '3V3', 'I2C_SCL', p(194, 8), 'Pull-up SCL')

# --- ToF: vorne, links, rechts auf Steck-Platinchen; unten direkt -------------
# Pinfolge Rev 0.3: Pin 1 kam auf der Pin-1-Seite dazu (XSHUT vom Expander),
# Pins 2-7 liegen genau da, wo vorher 1-6 lagen. Der alte XSHUT-Pin (jetzt 7)
# ist der IR-Sender, seine Leitung zum ESP blieb liegen.
for i, (ref, side, xs, ir, tx) in enumerate([('J5', 'vorne', 'XSHUT_V', 'IR_V', 'IR_TX_V'),
                                             ('J6', 'links', 'XSHUT_L', 'IR_L', 'IR_TX_L'),
                                             ('J7', 'rechts', 'XSHUT_R', 'IR_R', 'IR_TX_R')]):
    part(ref, 'Connector:Conn_01x07_Socket', f'ToF {side}', 'Connector_PinSocket_1.27mm:PinSocket_1x07_P1.27mm_Vertical', 'C22438073',
         {'1': xs, '2': ir, '3': '3V3', '4': 'GND', '5': 'I2C_SDA', '6': 'I2C_SCL', '7': tx}, p(196, 26 + i * 14), ty=11.43,
         desc='Buchse 1,27 mm, THT. XSHUT IR_RX 3V3 GND SDA SCL IR_TX, Platinchen mit VL53L0X, IR-Empfaenger und IR-LED')
# XSHUT der drei Steck-ToF ueber I2C. Kein externer Pull-up/-down: der PCA9536
# startet mit Eingaengen und 100 k Pull-up (Sensoren an). Die Firmware schreibt
# zuerst Ausgang = 0, dann Richtung = Ausgang, und gibt die Sensoren einzeln frei.
part('U13', 'Interface_Expansion:PCA9536D', 'PCA9536DGKR', 'Package_SO:VSSOP-8_3x3mm_P0.65mm', 'C2649389',
     {'1': 'XSHUT_V', '2': 'XSHUT_L', '3': 'XSHUT_R', '4': 'GND', '5': None, '6': 'I2C_SCL', '7': 'I2C_SDA',
      '8': '3V3'}, p(210, 30), ty=7.62, desc='I2C 0x41 (fest). P0-P2 = XSHUT vorne, links, rechts. P3 frei')
Cv('C26', '100n', '3V3', 'GND', p(222, 30))
part('U8', 'Sensor_Distance:VL53L0CXV0DH1', 'VL53L4CD', 'Sensor_Distance:ST_VL53L1x', 'C3178291',
     {'1': '3V3', '2': 'GND', '3': 'GND', '4': 'GND', '5': 'XSHUT_U', '6': 'GND', '7': 'TOF_INT', '8': None,
      '9': 'I2C_SDA', '10': 'I2C_SCL', '11': '3V3', '12': 'GND'}, p(18, 116), ty=12.7,
     desc='ToF nach unten (Tischkante), Unterseite. VL53L4CD ist pinkompatibel zum VL53L0X')
Cv('C20', '100n', '3V3', 'GND', p(4, 110))
Cv('C21', '4.7u', '3V3', 'GND', p(4, 120))
Rv('R23', '10k', '3V3', 'TOF_INT', p(36, 108), 'GPIO1 Open Drain')

# --- IMU ------------------------------------------------------------------
part('U9', 'Sensor_Motion:LSM6DS3', 'LSM6DS3TR-C', 'Package_LGA:LGA-14_3x2.5mm_P0.5mm_LayoutBorder3x4y', 'C967633',
     {'1': 'GND', '2': 'GND', '3': 'GND', '4': 'IMU_INT', '5': '3V3', '6': 'GND', '7': 'GND', '8': '3V3',
      '9': None, '10': None, '11': None, '12': '3V3', '13': 'I2C_SCL', '14': 'I2C_SDA'}, p(58, 116), ty=12.7,
     desc='I2C 0x6A (SA0 an GND), CS an VDDIO = I2C. SDx/SCx an GND')
Cv('C22', '100n', '3V3', 'GND', p(44, 110))
Cv('C23', '100n', '3V3', 'GND', p(44, 120))

# --- Mikrofon -------------------------------------------------------------
part('U10', 'robobuddy-s3:MP34DT05-A', 'MP34DT05TR-A', 'robobuddy-s3:ST_HCLGA-4LD_3x4mm', 'C2688664',
     {'1': '3V3', '2': 'GND', '3': 'MIC_CLK', '4': 'MIC_DATA', '5': 'GND'}, p(90, 116), ty=8.89,
     desc='PDM, Schallloch oben')
Cv('C24', '100n', '3V3', 'GND', p(78, 110))
Cv('C25', '1u', '3V3', 'GND', p(78, 120))

# --- Liniensensor: Platinchen unter dem Unterteil, per Kabel ----------------
part('J9', 'Connector:Conn_01x06_Socket', 'LINIE', 'Connector_JST:JST_SH_SM06B-SRSS-TB_1x06-1MP_P1.00mm_Horizontal', 'C160405',
     {'1': '3V3', '2': 'LINE_IR_K', '3': 'LINE1', '4': 'LINE2', '5': 'LINE3', '6': 'GND'}, p(110, 116), ty=10.16,
     desc='JST-SH 6P: 3V3, IR-LED-Kathoden geschaltet, 3x Fototransistor, GND')
part('Q8', 'Transistor_FET:2N7002', '2N7002', SOT23, 'C8545',
     {'1': 'LINE_IR_EN', '2': 'GND', '3': 'LINE_IR_K'}, p(124, 116), desc='IR-LEDs an/aus (Fremdlicht abziehen)')
Rv('R24', '100k', 'LINE_IR_EN', 'GND', p(118, 126), 'IR aus beim Booten')

# --- Summer ---------------------------------------------------------------
# Zwei Widerstaende teilen sich die Verlustleistung bei dauerhaftem HIGH.
for ref, a, b, x in [('R27', 'VSYS', 'BZ_MID', 134), ('R38', 'BZ_MID', 'BZ_P', 140)]:
    part(ref, 'Device:R_Small', '22', 'Resistor_SMD:R_1206_3216Metric', 'C17958',
         {'1': a, '2': b}, p(x, 110), desc='Summer, 1206 250 mW, Lautstaerke am Muster pruefen')
part('BZ1', 'Device:Buzzer', 'MLT-5020', 'robobuddy-s3:Buzzer_MLT-5020', 'C94598',
     {'1': 'BZ_P', '2': 'BZ_K'}, p(142, 120), desc='Magnetisch, passiv, Resonanz 4 kHz')
part('D2', 'Device:D_Small', '1N4148W', 'Diode_SMD:D_SOD-123', 'C81598',
     {'1': 'BZ_P', '2': 'BZ_K'}, p(150, 120), rot=90, desc='Freilauf')
part('Q9', 'Transistor_FET:AO3400A', 'AO3400A', SOT23, 'C20917',
     {'1': 'BZ_G', '2': 'GND', '3': 'BZ_K'}, p(146, 128))
Rv('R25', '100', 'BUZZER', 'BZ_G', p(136, 128))
Rv('R26', '100k', 'BZ_G', 'GND', p(140, 134), 'aus beim Booten')

# --- Status-LED: RGB, gemeinsame Anode an 3V3, Kathoden direkt an GPIOs (aktiv low)
part('D4', 'Device:LED_RGBA', 'RGB 1615', 'robobuddy-s3:LED_RGB_1615', 'C273610',
     {'1': 'LED_RK', '2': 'LED_GK', '3': 'LED_BK', '4': '3V3'}, p(174, 116), ty=8.89,
     desc='TJ-S1615SW6TGLCCYRGB-A5, gemeinsame Anode. Pad-Reihenfolge beim Footprint am Datenblatt pruefen')
Rv('R28', '220', 'LED_R', 'LED_RK', p(164, 110), 'Rot ~6 mA')
Rv('R29', '100', 'LED_G', 'LED_GK', p(164, 118), 'Gruen, Vf 2,8-3,6 V: an 3,3 V nur wenige mA')
Rv('R30', '100', 'LED_B', 'LED_BK', p(164, 126), 'Blau, Vf 2,8-3,6 V: an 3,3 V nur wenige mA')

# --- Display --------------------------------------------------------------
part('J4', 'Connector:Conn_01x07_Socket', 'DISPLAY GC9A01', 'Connector_PinSocket_2.54mm:PinSocket_1x07_P2.54mm_Horizontal', 'C22438148',
     {'1': '3V3', '2': 'GND', '3': 'TFT_SCK', '4': 'TFT_MOSI', '5': 'TFT_DC', '6': 'TFT_CS', '7': 'TFT_RST'},
     p(196, 116), ty=11.43, desc='Buchse 2,54 mm gewinkelt, THT. Display wird aufgesteckt')

# --- Touch ----------------------------------------------------------------
# Zwei Loetpunkte zum Anloeten einer Elektrode (Draht, Kupferfolie im Oberteil).
# 470 Ohm in Serie nahe am ESP gegen ESD und Einkopplung.
for i, (side, x) in enumerate([('L', 200), ('R', 212)]):
    Rv(f'R{39 + i}', '470', f'TOUCH_{side}', f'TOUCH_{side}_PAD', p(x, 136), f'Touch {side}, nahe am ESP')
    part(f'TP{9 + i}', 'Connector:TestPoint', f'TOUCH {side}', 'TestPoint:TestPoint_Pad_D1.0mm', '',
         {'1': f'TOUCH_{side}_PAD'}, p(x + 6, 136), bom=False, desc='Loetpad 1 mm fuer Touch-Elektrode (duenner Draht)')

# --- Testpunkte, Befestigung ----------------------------------------------
for i, net in enumerate(['BAT+', 'GND', 'VBUS', 'VSYS', 'V5_SERVO', '3V3', 'UART_TX', 'UART_RX']):
    part(f'TP{i + 1}', 'Connector:TestPoint', f'TP_{net}', 'TestPoint:TestPoint_Pad_D1.0mm', '',
         {'1': net}, p(4 + i * 6, 140), bom=False)
for i in range(1):   # nur noch der Passstift des Unterteils bei (56,5 / 23)
    part(f'H{i + 1}', 'Mechanical:MountingHole', 'M2', 'MountingHole:MountingHole_2.2mm_M2', '',
         {}, p(56 + i * 6, 140), bom=False)

PWR_FLAGS = ['GND', 'BATN', 'DW_VDD', 'J_BATP', 'VBUS', 'VSYS']
FLAG_AT = (76, 140)

NOTES = [
    (p(2, 4), 'Akku, Verpolschutz'),
    (p(2, 32), 'Zellschutz DW01A + 2x FS8205A'),
    (p(28, 4), 'Strom + Spannung: INA226'),
    (p(60, 4), 'Lader TP4056, nur aus VBUS'),
    (p(100, 4), 'USB-C + ESD'),
    (p(40, 62), 'Power Path: 2x ideale Diode, dann Ein/Aus, dann 3,3 V'),
    (p(2, 62), 'Servo-Schiene 5 V (TPS61023)'),
    (p(146, 4), 'ESP32-S3-MINI-1'),
    (p(186, 4), 'I2C + ToF-Platinchen'),
    (p(2, 104), 'ToF unten'),
    (p(42, 104), 'IMU'),
    (p(76, 104), 'Mikrofon'),
    (p(104, 104), 'Liniensensor'),
    (p(134, 104), 'Summer'),
    (p(160, 104), 'Status-LED'),
    (p(190, 104), 'Display'),
    (p(2, 136), 'Testpunkte, Befestigung'),
]

# ---------------------------------------------------------------- symbols --
_libs = {}


def lib(name):
    if name not in _libs:
        path = os.path.join(PROJ, f'{LIBNAME}.kicad_sym') if name == LIBNAME else \
            os.path.join(KICAD_SYMS, f'{name}.kicad_sym')
        tree = parse(open(path, encoding='utf-8').read())
        _libs[name] = {x[1]: x for x in find(tree, 'symbol')}
    return _libs[name]


def flat_symbol(lib_id):
    """Return the symbol with any `extends` resolved, named lib:name."""
    libname, name = lib_id.split(':')
    syms = lib(libname)
    s = syms[name]
    ext = find1(s, 'extends')
    if ext:
        base = flat_symbol(f'{libname}:{ext[1]}')
        own = {x[1]: x for x in find(s, 'property')}
        out = [Sym('symbol'), lib_id]
        for x in base[2:]:
            if isinstance(x, list) and x[0] == 'property' and x[1] in own:
                out.append(own.pop(x[1]))
            elif isinstance(x, list) and x[0] == 'symbol':
                sub = list(x)
                sub[1] = name + sub[1][len(ext[1]):]
                out.append(sub)
            else:
                out.append(x)
        # keep the properties that only the child has, before the units
        idx = next(i for i, x in enumerate(out) if isinstance(x, list) and x[0] == 'symbol')
        for v in own.values():
            out.insert(idx, v)
        return out
    out = list(s)
    out[1] = lib_id
    return out


def pins_of(sym):
    res = {}
    for sub in find(sym, 'symbol'):
        for pn in find(sub, 'pin'):
            at = find1(pn, 'at')
            num = find1(pn, 'number')[1]
            res[num] = (float(at[1]), float(at[2]), int(float(at[3])) if len(at) > 3 else 0)
    return res


def rotate(x, y, rot):
    # symbol coordinates are y-up; schematic is y-down
    for _ in range(rot // 90):
        x, y = -y, x
    return x, -y


# ------------------------------------------------------------------- build --
def eff(size=1.27, hide=False, justify=None):
    e = [Sym('effects'), [Sym('font'), [Sym('size'), size, size]]]
    if justify:
        e.append([Sym('justify'), Sym(justify)])
    if hide:
        e.append([Sym('hide'), Sym('yes')])
    return e


def prop(name, value, at, hide=False, justify=None):
    return [Sym('property'), name, value, [Sym('at'), at[0], at[1], 0], eff(hide=hide, justify=justify)]


def label(net, x, y, ang):
    just = 'left' if ang in (0, 90) else 'right'
    return [Sym('label'), net, [Sym('at'), x, y, ang],
            [Sym('fields_autoplaced'), Sym('yes')],
            eff(justify=just), [Sym('uuid'), uid('label', net, x, y)]]


def build():
    lib_symbols = [Sym('lib_symbols')]
    used = {}
    for pt in PARTS:
        if pt['lib'] not in used:
            used[pt['lib']] = flat_symbol(pt['lib'])
    used['power:PWR_FLAG'] = flat_symbol('power:PWR_FLAG')
    lib_symbols += list(used.values())

    TWO_PIN = ('Device:R_Small', 'Device:C_Small', 'Device:C_Polarized_Small')
    body = []
    points = {}

    def claim(ax, ay, net, who):
        key = (round(ax, 2), round(ay, 2))
        if key in points:
            if points[key][1] == net and net is not None:
                return False  # gestapelte Pins (USB-C) mit gleichem Netz: ein Label reicht
            raise SystemExit(f'{who} at {key} collides with {points[key]}')
        points[key] = (who, net)
        return True

    for pt in PARTS:
        sym = used[pt['lib']]
        x, y = pt['at']
        rot = pt['rot']
        inst = [Sym('symbol'), [Sym('lib_id'), pt['lib']], [Sym('at'), x, y, rot], [Sym('unit'), 1],
                [Sym('exclude_from_sim'), Sym('no')],
                [Sym('in_bom'), Sym('yes' if pt['bom'] else 'no')],
                [Sym('on_board'), Sym('yes')],
                [Sym('dnp'), Sym('no')],
                [Sym('uuid'), uid('sym', pt['ref'])]]
        if pt['lib'] in TWO_PIN and rot == 0:
            # vertical part, its labels run up and down: text goes beside it
            inst += [prop('Reference', pt['ref'], (x + 2.54, y - 1.27), justify='left'),
                     prop('Value', pt['value'], (x + 2.54, y + 1.27), justify='left')]
        elif pt['ref'].startswith(('Q', 'U')) or pt['ref'] == 'J8':
            side = 6.35 if pt['ref'].startswith('Q') else 5.08
            inst += [prop('Reference', pt['ref'], (x + side, y - pt['ty']), justify='left'),
                     prop('Value', pt['value'], (x + side, y + pt['ty']), justify='left')]
        else:
            inst += [prop('Reference', pt['ref'], (x, y - pt['ty'])),
                     prop('Value', pt['value'], (x, y + pt['ty']))]
        inst += [
                prop('Footprint', pt['fp'], (x, y), hide=True),
                prop('Datasheet', '', (x, y), hide=True),
                prop('Description', pt['desc'], (x, y), hide=True),
                prop('LCSC', pt['lcsc'], (x, y), hide=True),
                prop('Kit', 'THT-Kit' if pt['kit'] else '', (x, y), hide=True)]
        pins = pins_of(sym)
        for num in sorted(pins, key=lambda n: (len(n), n)):
            inst.append([Sym('pin'), num, [Sym('uuid'), uid('pin', pt['ref'], num)]])
        inst.append([Sym('instances'), [Sym('project'), PROJECT,
                                         [Sym('path'), '/' + ROOT, [Sym('reference'), pt['ref']], [Sym('unit'), 1]]]])
        body.append(inst)

        for num, net in pt['pins'].items():
            px, py, pang = pins[num]
            dx, dy = rotate(px, py, rot)
            ax, ay = round(x + dx, 2), round(y + dy, 2)
            out = (pang + 180 + rot) % 360
            if not claim(ax, ay, net, f"{pt['ref']}.{num}"):
                continue
            if net is None:
                body.append([Sym('no_connect'), [Sym('at'), ax, ay], [Sym('uuid'), uid('nc', pt['ref'], num)]])
            else:
                body.append(label(net, ax, ay, out))
        missing = set(pins) - set(pt['pins'])
        if missing:
            raise SystemExit(f"{pt['ref']}: pins without net: {sorted(missing)}")

    for i, net in enumerate(PWR_FLAGS):
        x, y = p(FLAG_AT[0] + i * 5, FLAG_AT[1])
        ref = f'#FLG{i + 1:02d}'
        claim(x, y, net, ref)
        body.append([Sym('symbol'), [Sym('lib_id'), 'power:PWR_FLAG'], [Sym('at'), x, y, 0], [Sym('unit'), 1],
                     [Sym('exclude_from_sim'), Sym('no')], [Sym('in_bom'), Sym('yes')],
                     [Sym('on_board'), Sym('yes')], [Sym('dnp'), Sym('no')],
                     [Sym('uuid'), uid('flag', net)],
                     prop('Reference', ref, (x, y - 3.81), hide=True),
                     prop('Value', 'PWR_FLAG', (x, y - 3.81)),
                     prop('Footprint', '', (x, y), hide=True),
                     prop('Datasheet', '', (x, y), hide=True),
                     [Sym('pin'), '1', [Sym('uuid'), uid('flagpin', net)]],
                     [Sym('instances'), [Sym('project'), PROJECT,
                                         [Sym('path'), '/' + ROOT, [Sym('reference'), ref], [Sym('unit'), 1]]]]])
        body.append(label(net, x, y, 270))

    for (x, y), text in NOTES:
        body.append([Sym('text'), text, [Sym('exclude_from_sim'), Sym('no')], [Sym('at'), x, y, 0],
                     [Sym('effects'), [Sym('font'), [Sym('size'), 2, 2], [Sym('bold'), Sym('yes')]],
                      [Sym('justify'), Sym('left')]],
                     [Sym('uuid'), uid('note', text)]])

    sch = [Sym('kicad_sch'), [Sym('version'), 20231120], [Sym('generator'), 'gen_sch.py'],
           [Sym('generator_version'), '1'], [Sym('uuid'), ROOT], [Sym('paper'), PAPER],
           [Sym('title_block'), [Sym('title'), TITLE], [Sym('rev'), REV],
            [Sym('company'), 'KidsLab'],
            [Sym('comment'), 1, 'Erzeugt von tools/gen_sch.py - Netze nur dort aendern']],
           lib_symbols] + body + [[Sym('sheet_instances'), [Sym('path'), '/', [Sym('page'), '1']]]]
    with open(os.path.join(OUTDIR, f'{PROJECT}.kicad_sch'), 'w', encoding='utf-8') as f:
        f.write(dump(sch) + '\n')


if __name__ == '__main__':
    build()
