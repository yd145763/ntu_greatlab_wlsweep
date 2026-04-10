import pyvisa
import time
import pandas as pd
import matplotlib.pyplot as plt

# --- CONFIGURATION ---
LASER_ADDR = 'GPIB0::10::INSTR'
METER_ADDR = 'USB0::0x1FDE::0x0005::82202173::INSTR'

# Sweep Parameters
START_WL = 1550.0
STOP_WL = 1600.0
STEP_WL = 1
TIME_INTERVAL = 1
CSV_FILENAME = "ntu_sweep_results_calibrated.csv"

rm = pyvisa.ResourceManager()

def run_sweep_and_plot():
    laser = None
    meter = None
    data = []
    
    try:
        print(f"--- Starting Calibrated Sweep: {START_WL}nm to {STOP_WL}nm ---")
        laser = rm.open_resource(LASER_ADDR)
        meter = rm.open_resource(METER_ADDR, read_termination='\n')
        
        laser.timeout = 20000
        
        # Initialize
        laser.write("SYST:REM")
        meter.write("CHAN 1")
        meter.write("UNIT DBM")
        
        laser.write("OUTP ON")
        print("Laser ON. Stabilizing...")
        time.sleep(2)

        # Execution Loop
        current_wl = START_WL
        while current_wl <= STOP_WL:
            # 1. Update Laser Wavelength
            laser.write(f"L {current_wl}")
            
            # 2. Update Power Meter Calibration Wavelength (The Fix!)
            # Using CHAN 1;WAVE to ensure the calibration follows the laser
            meter.write(f"CHAN 1;WAVE {current_wl}")
            
            print(f"Moving to {current_wl:.2f} nm...", end="\r")
            time.sleep(TIME_INTERVAL) 
            
            # 3. Capture Power
            power_str = meter.query("CHAN 1;POW?").strip()
            
            try:
                power_val = float(power_str)
                print(f"WL: {current_wl:.2f} nm | Power: {power_val} dBm")
                data.append({"Wavelength": current_wl, "Power_dBm": power_val})
            except ValueError:
                print(f"\n[!] Invalid data at {current_wl}nm: {power_str}")
            
            current_wl += STEP_WL

        # Wrap up (CSV & Plot)
        df = pd.DataFrame(data)
        df.to_csv(CSV_FILENAME, index=False)
        
        plt.figure(figsize=(10, 6))
        plt.plot(df['Wavelength'], df['Power_dBm'], marker='o', color='r')
        plt.title("Calibrated Transmission Spectrum")
        plt.xlabel("Wavelength (nm)")
        plt.ylabel("Power (dBm)")
        plt.grid(True)
        plt.show()

    except Exception as e:
        print(f"\n[!] Error: {e}")
    finally:
        if laser: laser.write("OUTP OFF"); laser.close()
        if meter: meter.close()

if __name__ == "__main__":
    run_sweep_and_plot()
