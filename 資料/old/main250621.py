####################  ElevatorBoy  ##########################################################
#
# 25-03-30 Ver 2.2 パッシブブザー　ファイナルファンタジー
#          var 2.3 
#
#############################################################################################
from machine import Pin, PWM, Timer
from ir_rx.nec import NEC_8
from time import sleep

led = Pin('LED', Pin.OUT)

led.on()

#   ＤＩＰ１
#   設置場所判断
#   ＯＦＦなら北側　ＯＮなら南側
#   南側の場合は赤外線受信時のＧＰＩＯを交換する　
#   北側　
#       １Ｆ　２６
#       ２Ｆ  ２７
#   南側　
#       １Ｆ　２７
#       ２Ｆ  ２６

dip1 = Pin(19, Pin.IN, Pin.PULL_DOWN) 

#   ＤＩＰ２
#   ＯＮ　パッシブブザーを鳴らす

dip2 = Pin(20, Pin.IN, Pin.PULL_DOWN) 

#   ＤＩＰ３
#   ＯＮ　サーボモーターゼロ位置
dip3 = Pin(21, Pin.IN, Pin.PULL_DOWN) 

print("dip2", dip2.value())

led2 = Pin(14,Pin.OUT)

buzzer = PWM(Pin(4))

# 音階周波数
#ﾄﾞ ﾚb   ﾚ    ﾐb   ﾐ   ﾌｧ  ｿb   ｿ   ﾗb   ﾗ   ｼb   ｼ
#REST=    0
C3, Db3, D3, Eb3, E3, F3, Gb3, G3, Ab3, A3, Bb3, B3 = 131, 139, 147, 156, 165, 175, 185, 196, 208, 220, 233, 247
C4, Db4, D4, Eb4, E4, F4, Gb4, G4, Ab4, A4, Bb4, B4 = 262, 277, 294, 311, 330, 349, 370, 392, 415, 440, 466, 494
C5, Db5, D5, Eb5, E5, F5, Gb5, G5, Ab5, A5, Bb5, B5 = 523, 554, 587, 622, 659, 698, 740, 784, 831, 880, 932, 988
C6, Db6, D6, Eb6, E6, F6, Gb6, G6, Ab6, A6, Bb6, B6 =1047,1109,1175,1245,1319,1397,1480,1568,1661,1760,1865,1976
C7, Db7, D7, Eb7, E7, F7, Gb7, G7, Ab7, A7, Bb7, B7 =2093,2217,2349,2489,2637,2793,2959,3135,3322,3520,3729,3951

# 勝利のファンファーレ　↑　1音上げる　　ｂ　半音下げる　

# ド↑ ド↑ ド↑ ド↑　　ラ♭ シ♭　　ド↑ シ♭ ド
# ソ ファ ソ ファ　　シ♭ シ♭ ラ シ♭ ラ ラ
# ソ ファ ミ ファ レ
# ソ ファ ソ ファ　　シ♭ シ♭ ラ シ♭ ラ ラ
# ソ ファ ソ シ♭ ド↑
# ソ ファ ソ ファ　　シ♭ シ♭ ラ シ♭ ラ ラ
# ソ ファ ミ ファ レ
# ソ ファ ソ ファ　　シ♭ シ♭ ラ シ♭ ラ ラ
# ソ ファ ソ シ♭ ド↑

melodyFF = [
    C6, C6, C6, C6, Ab5, Bb5, C6, 0, Bb5, C5, 0, 
    G5, F5, G5, F5, Bb5, Bb5, A5, Bb5, A5, A5,
    G5, F5, E5, F5, D5, 0,
    G5, F5, G5, F5, Bb5, Bb5, A5, Bb5, A5, A5,
    G5, F5, E5, Bb5, C6, 0,
    G5, F5, G5, F5, Bb5, Bb5, A5, Bb5, A5, A5,
    G5, F5, E5, F5, D5, 0,
    G5, F5, G5, F5, Bb5, Bb5, A5, Bb5, A5, A5,
    G5, F5, E5, Bb5, C6
]

note_durationsFF = [
    100, 100, 100, 400, 400, 400, 100, 200, 100, 1200, 200, 
    400, 400, 400, 100, 400, 100, 400, 100, 600, 100, 
    400, 400, 400, 100, 1200, 200,
    400, 400, 400, 100, 400, 100, 400, 100, 600, 100, 
    400, 400, 400, 100, 1200, 200,
    400, 400, 400, 100, 400, 100, 400, 100, 600, 100, 
    400, 400, 400, 100, 1200, 200,
    400, 400, 400, 100, 400, 100, 400, 100, 600, 100, 
    400, 400, 400, 100, 1200
]

# マリオブラザーズ　１ＵＰ　　↑　1音上げる　　ｂ　半音下げる　

melodyMB = [
    E6, G6, E7, C7, D7, G7
]

note_durationsMB = [
    100, 100, 100, 100, 100, 100
]

def play_tone(frequency, duration):
    if frequency == 0: #無音時間

        buzzer.duty_u16(0) 
        sleep(duration/1000)

    else:

        buzzer.freq(frequency)
        buzzer.duty_u16(32768) #32768
        sleep(duration/1000)
        buzzer.duty_u16(0)

    sleep(0.05)  # 音符の間に短い間隔を置く

def PassiveB(melody, note_durations):

    for i in range(len(melody)):
        play_tone(melody[i], note_durations[i])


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

#角度(degree)からデュティー比を0〜65535 の範囲の値として返す関数
def servo_value(degree):
    return int((degree * 9.5 / 180 + 2.5) * 65535 / 100)

def servo_move(GPIO_NO, myFloor):

    servo = PWM(Pin(GPIO_NO))
    servo.freq(50)

    print(myFloor,GPIO_NO)

    led2.value(1)

    if dip2.value() == 1:

        PassiveB(melodyMB, note_durationsMB)

    if myFloor == '1f':
        myServoI = 25
        myServoC = 55
    else:
        myServoI = 160
        myServoC = 130

    if dip3.value() == 1:

        myServoI = 0
        myServoC = 0

    servo.duty_u16(servo_value(myServoI))
    sleep(0.5)
    servo.duty_u16(servo_value(myServoC))
    sleep(1)
    servo.duty_u16(servo_value(myServoI))

    led2.value(0) 



# 赤外線の信号を受信時に呼び出されるコールバック関数
def callback(data, addr, ctrl):

    global last_code
    if data < 0:  # repeat code -> 同じキーが繰り返しが押されたときの処理
        pass
    else:
        last_code = data
        print(data) # キーデータに対応する文字列を表示します
        if dip1.value() == 1:
            if data == 64 or data == 0x12 or data ==10: 
                servo_move(28,'1f')   
            else:
                servo_move(00,'2f')       
        else:
            if data == 64 or data == 0x12 or data ==10: 
                servo_move(00,'2f')       
            else:
                servo_move(28,'1f')   

# 16番ピンを使用するようにして、NEC 8bitクラスを初期化。上記のcallback関数を登録します。
ir = NEC_8(Pin(16, Pin.IN), callback)

tact_1f = Pin(17, Pin.IN, Pin.PULL_DOWN)    
tact_2f = Pin(15, Pin.IN, Pin.PULL_DOWN)    

#print(tact_1f.value())

#tact_1f.irq(trigger=Pin.IRQ_RISING, handler=servo_move(28,'1f'))
#tact_2f.irq(trigger=Pin.IRQ_RISING, handler=servo_move(00,'2f'))

while True: 

    if tact_1f.value() == 1:

        servo_move(28,'1f')           

    elif tact_2f.value() == 1:

        servo_move(00,'2f')           

#if __name__ == "__main__":
#    main()
