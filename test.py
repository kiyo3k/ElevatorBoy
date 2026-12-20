from machine import Pin, PWM, ADC, lightsleep
from utime import sleep, sleep_ms
import neopixel

from ir_rx.nec import NEC_8

UledON = Pin(18, Pin.OUT)

UledON.value(1)
sleep(1)
UledON.value(0)

UledOFF = Pin(17, Pin.OUT)

UledOFF.value(1)
sleep(1)
UledOFF.value(0)


# オプトサプライ赤外線リモコンのデータと対応するボタンのメッセージ
keydata = {
0x12:"Power ON",
0x1A:"Power OFF",
0x1E:"Mode",
0x58:"C button",
0xB1:"Upper left button",
0xA0:"Up button",
0x21:"Upper right button",
0x10:"Left button",
0x20:"Center button",
0x80:"Right button",
0x11:"Bottom left button",
0x00:"Down button",
0x81:"Bottom right button",
0xFF:"N/A"
}
last_code=0xFF


# 赤外線の信号を受信時に呼び出されるコールバック関数
def callback(data, addr, ctrl):

    global last_code
    if data < 0:  # repeat code -> 同じキーが繰り返しが押されたときの処理
        pass
    else:
        last_code = data
        print(data) # キーデータに対応する文字列を表示します
        if data == 64 or data == 0x12 or data ==10: 
            UledON.value(1)
            UledOFF.value(0)
        else:
            UledOFF.value(1)
            UledON.value(0)

ir = NEC_8(Pin(16, Pin.IN), callback)

def main():

    while True: 

        pass


if __name__ == "__main__":
   main()