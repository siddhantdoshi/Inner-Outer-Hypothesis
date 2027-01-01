"""Switch the history makers to the backward method. import fast; fast.on()"""
import history_v2 as N,back as B
def on(): N.run=B.run; N.pace=lambda c,a:None
