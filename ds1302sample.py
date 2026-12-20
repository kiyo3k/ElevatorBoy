from machine import Pin
from rtc.ds1302 import DS1302

ds = DS1302(Pin(2),Pin(3),Pin(4))

#ds.date_time() # returns the current datetime.
ds.date_time([2026, 5, 16, 1, 20, 45, 1]) # set datetime.


#print(ds.hour()) # returns hour.
print(ds.date_time())
#ds.second(10) # set second to 10