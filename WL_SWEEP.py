import pyvisa

rm = pyvisa.ResourceManager()
# Using the COM port we identified earlier
laser = rm.open_resource('ASRL6::INSTR') 
laser.baud_rate = 9600 # Double check this on the laser menu!

try:
    print("Testing connection...")
    # This asks the laser 'Who are you?'
    identity = laser.query('*IDN?')
    print("Success! Laser is:", identity)
except Exception as e:
    print("Connection failed. Check if the 'Local' button is lit on the laser.")
    print("Error details:", e)
finally:
    laser.close()