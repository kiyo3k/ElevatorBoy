####################  ElevatorBoy  ##########################################################
#
#  Peter Hinch氏作成のirモジュールを使用　感謝
#
# 25-06-07 Ver 0.3    ・DIP4実装
# 25-07-12 Ver 0.4    ・RTC実装 DS1302
#                       ログ取得機能実装                   
#
# 25-08-28 ver 0.5    ・DeepSleep LightSleep test　失敗
# 26-03-29 ver 0.6    ・ポテンショメータ実装
#                      電圧値によりサーボモーター変動値を補正 
#                      パーツ位置変更によりGPIO変更                    
# 26-06-15 ver 0.7    ・LightSleep実装
# 26-06-30 ver 0.8    ・Xaio-rp2350 A4 Stepping 対応 
#                       RTC廃止
#
# 26-08-12 Ver 0.9    ・起動音追加
# 26-09-13 Ver 1.0    ・DIP4追加　ON - LightSleep 
#
#############################################################################################
from machine import Pin, PWM, ADC, lightsleep
from utime import sleep, sleep_ms
import neopixel

from ir_rx.nec import NEC_8
#from rtc.ds1302 import DS1302


#   DIP1    Change depending on the orientation of the IRtransmitter
#
#   ON　
#       1F GPIO07
#       2f GPIO06
#   OFF　
#       1F GPIO06
#       2F GPIO07

dip1 = Pin(3, Pin.IN, Pin.PULL_DOWN) 


#   DIP2 
#
#   ON  
#       Sound the passive buzzer

dip2 = Pin(4, Pin.IN, Pin.PULL_DOWN) 


#   DIP3
# 
#   ON 
#       ServoMotor Initiai Position

dip3 = Pin(2, Pin.IN, Pin.PULL_DOWN) 

#   DIP4
# 
#   ON 
#       LightSleep ON

dip4 = Pin(1, Pin.IN, Pin.PULL_DOWN) 


# User LED
#
# LightSleepオフ時にはユーザーLED点灯させる
# Xiaoなんで０で点灯


Uled = Pin(25, Pin.OUT)

if dip4.value() == 1:

    Uled.value(1)

else:

    Uled.value(0)


#   RGB LED

power = Pin(23, Pin.OUT)
power.value(1)

np = neopixel.NeoPixel(Pin(22), 1)



#   PassiveBuzzer   #########################################################################

buzzer = PWM(Pin(5))

#   起動音

buzzer.freq(1047)
# デューティ比を12.5%（65535 * 0.125 = 8192）にして音を尖らせる
buzzer.duty_u16(3000)
sleep_ms(20) # 一瞬だけ鳴らす
    
buzzer.duty_u16(0)
sleep_ms(85)
    
# ----------------------------------------------------
# 2音目：主音（E7 = 約2637Hz ＋ 滑らかなフェードアウト）
# ----------------------------------------------------
buzzer.freq(2637)
    
# 音量を12.5%から0%へ滑らかに落とす（ゲームボーイの音量減衰を再現）
# ループ速度とステップ数で減衰の余韻を調整しています
current_duty = 8192
while current_duty > 0:
    buzzer.duty_u16(current_duty)
    current_duty -= 250 # 音量を下げる幅
    if current_duty < 0:
        current_duty = 0
    sleep_ms(20) # 減衰のスピード
        
# 完全に停止
buzzer.duty_u16(0)
buzzer.deinit()


# 音階周波数
#ﾄﾞ ﾚb   ﾚ    ﾐb   ﾐ   ﾌｧ  ｿb   ｿ   ﾗb   ﾗ   ｼb   ｼ
#REST=    0
C3, Db3, D3, Eb3, E3, F3, Gb3, G3, Ab3, A3, Bb3, B3 = 131, 139, 147, 156, 165, 175, 185, 196, 208, 220, 233, 247
C4, Db4, D4, Eb4, E4, F4, Gb4, G4, Ab4, A4, Bb4, B4 = 262, 277, 294, 311, 330, 349, 370, 392, 415, 440, 466, 494
C5, Db5, D5, Eb5, E5, F5, Gb5, G5, Ab5, A5, Bb5, B5 = 523, 554, 587, 622, 659, 698, 740, 784, 831, 880, 932, 988
C6, Db6, D6, Eb6, E6, F6, Gb6, G6, Ab6, A6, Bb6, B6 =1047,1109,1175,1245,1319,1397,1480,1568,1661,1760,1865,1976
C7, Db7, D7, Eb7, E7, F7, Gb7, G7, Ab7, A7, Bb7, B7 =2093,2217,2349,2489,2637,2793,2959,3135,3322,3520,3729,3951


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
        sleep(duration / 1000)

    else:

        buzzer.freq(frequency)
        buzzer.duty_u16(32768) #32768
        sleep(duration /1000)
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

# rtc

#ds = DS1302(Pin(3),Pin(4),Pin(5))


# ADCピンを設定
ADC0 = ADC(Pin(26))
ADC1 = ADC(Pin(27))

Pvalue: int      #ポテンショメーター電圧値
pm: int   #ポテンショメーター位置　－５～５の整数　サーボモーターの補正値


#角度(degree)からデュティー比を0〜65535 の範囲の値として返す関数
def servo_value(degree):
    return int((degree * 9.5 / 180 + 2.5) * 65535 / 100)

def median(dataX):

    sorted_data = sorted(dataX)
    n = len(sorted_data)
    midX = n // 2
    
    # データ数が偶数の場合、真ん中2つの平均
    if n % 2 == 0:
        return (sorted_data[midX - 1] + sorted_data[midX]) / 2
    # データ数が奇数の場合、中央の値
    else:
        return sorted_data[midX]    


def potentio(myADC):

    Pvalues = []

   # 0-65535の範囲で値を読み取り
    if myADC == "ADC0":

        for i in range(0, 50):

            Pvalues.append(ADC0.read_u16())
    
            Pvalue = median(Pvalues)

    else:

        for i in range(0, 50):

            Pvalues.append(ADC1.read_u16())
    
            Pvalue = median(Pvalues)

    print(myADC, "adcvalue")
    print(Pvalue, "value")

    if Pvalue < 5999:
        pm = -10
    elif Pvalue < 11999:
        pm = -8
    elif Pvalue < 17999:
        pm = -6
    elif Pvalue < 23999:
        pm = -4
    elif Pvalue < 29999:
        pm = -2
    elif Pvalue < 35999:
        pm = 0
    elif Pvalue < 41999:
        pm = 2
    elif Pvalue < 47999:
        pm = 4
    elif Pvalue < 53999:
        pm = 6
    elif Pvalue < 59999:
        pm = 8
    else:
        pm = 10
    
    print("pm", pm)

    return int(pm)

def servo_move(myONOFF):

    if dip1.value() == 0:

        if myONOFF == 'ON':

            print("2f")

            potValue = potentio("ADC0")

            GPIO_NO = 7
            myServoI = 20
            myServoC = 50 + potValue

            np[0] = (255, 255, 255)        
            np.write()

        else:

            print("1f")

            potValue = potentio("ADC1")

            GPIO_NO = 6
            myServoI = 160
            myServoC = 130 - potValue

            np[0] = (0, 255, 0)        
            np.write()

    else:

        if myONOFF == 'ON':

            print("2f")

            potValue = potentio("ADC1")

            GPIO_NO = 6
            myServoI = 160
            myServoC = 130 - potValue

            np[0] = (255, 255, 255)        
            np.write()

        else:

            print("1f")

            potValue = potentio("ADC0")

            GPIO_NO = 7
            myServoI = 20
            myServoC = 50 + potValue

            np[0] = (0, 255, 0)        
            np.write()

    if dip2.value() == 1:

        PassiveB(melodyMB, note_durationsMB)

    if dip3.value() == 1:
        myServoI = 0
        myServoC = 0

#    print("myServoI ", myServoI)
#    print("myServoC ", myServoC)
#    print("potValue ", potValue)
#    print("dip1", dip1.value())

    servo = PWM(Pin(GPIO_NO))
    servo.freq(50)

    servo.duty_u16(servo_value(myServoI))
    sleep(0.5)
    servo.duty_u16(servo_value(myServoC))
    sleep(1)
    servo.duty_u16(servo_value(myServoI))
    sleep(1) 
    servo.deinit()

    np[0] = (0, 0, 0)        
    np.write()


'''    ###     ログ書き込み

    if dip4.value() == 1:

        LogName = "Elevatorboy.log"

        f = open(LogName,  "a")

        print(ds.date_time())

        f.write('%s' % (ds.date_time()))
        f.write(",")
        f.write('%s' % dip1.value())
        f.write(",")
        f.write('%s' % GPIO_NO)
        f.write(",")
        f.write('%s' % myONOFF)
        f.write(",")
        f.write('%s' % myGO)
        f.write("\n")

        f.close()

'''

# 赤外線の信号を受信時に呼び出されるコールバック関数
def callback(data, addr, ctrl):

    global last_code
    if data < 0:  # repeat code -> 同じキーが繰り返しが押されたときの処理
        pass
    else:
        last_code = data
        print(data) # キーデータに対応する文字列を表示します
        if data == 64 or data == 0x12 or data ==10: 
            servo_move('ON')       
        else:
            servo_move('OFF')       
        

ir = NEC_8(Pin(0, Pin.IN), callback)

def main():

    while True: 

        if dip4.value() == 1:
            print("lightsleep Start")
            lightsleep(400000) 
            print("lightsleep End")
            sleep(1)                    #外さないで！


if __name__ == "__main__":
   main()