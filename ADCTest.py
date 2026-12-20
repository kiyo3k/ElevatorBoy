
from machine import ADC, Pin, PWM
from time import sleep

#変数　型宣言

value: int      #ポテンショメーター電圧値
pm: int   #ポテンショメーター位置　－５～５の整数　サーボモーターの補正値

# ADCピン(GP26)を設定
pot = ADC(Pin(28))

#角度(degree)からデュティー比を0〜65535 の範囲の値として返す関数
def servo_value(degree):
    return int((degree * 9.5 / 180 + 2.5) * 65535 / 100)

def servo_move(pm):

    myServoI = 0
    myServoC = 0 + pm

    servo = PWM(Pin(16))
    servo.freq(50)

    servo.duty_u16(servo_value(myServoI))
    sleep(0.5)
    servo.duty_u16(servo_value(myServoC))
    sleep(1)
    servo.duty_u16(servo_value(myServoI))



while True:
    # 0-65535の範囲で値を読み取り
    value = pot.read_u16()
    print(value)

    if value < 5999:
        pm = -5
    elif value < 11999:
        pm = -4
    elif value < 17999:
        pm = -3
    elif value < 23999:
        pm = -2
    elif value < 29999:
        pm = -1
    elif value < 35999:
        pm = 0
    elif value < 41999:
        pm = 1
    elif value < 47999:
        pm = 2
    elif value < 53999:
        pm = 3
    elif value < 59999:
        pm = 4
    else:
        pm = 5

    print("pm ", pm)
    servo_move(pm)
    sleep(1)



