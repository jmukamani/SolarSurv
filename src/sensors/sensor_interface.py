"""
Solar-Powered Health Surveillance System - Sensor Interface Module
Hardware abstraction layer for sensor communication
"""

import time
import random
from typing import Dict, Any, Optional
from abc import ABC, abstractmethod


class SensorInterface(ABC):
    """
    Abstract base class for sensor interfaces
    """
    
    @abstractmethod
    def initialize(self) -> bool:
        """Initialize the sensor interface"""
        pass
    
    @abstractmethod
    def read_data(self) -> Dict[str, Any]:
        """Read sensor data"""
        pass
    
    @abstractmethod
    def is_operational(self) -> bool:
        """Check if sensor is operational"""
        pass


class TemperatureSensor(SensorInterface):
    """
    DS18B20 Temperature Sensor Interface
    """
    
    def __init__(self, sensor_id: str = "DS18B20_001"):
        self.sensor_id = sensor_id
        self.initialized = False
        self.base_temp = 36.5
        self.variance = 0.5
        
    def initialize(self) -> bool:
        """Initialize DS18B20 sensor"""
        try:
            # In real implementation:
            # - Initialize OneWire bus
            # - Search for DS18B20 devices
            # - Set resolution
            self.initialized = True
            return True
        except Exception as e:
            print(f"Temperature sensor initialization failed: {e}")
            return False
    
    def read_data(self) -> Dict[str, Any]:
        """Read temperature data"""
        if not self.initialized:
            return {"error": "Sensor not initialized"}
        
        # Simulate temperature reading
        variation = random.uniform(-self.variance, self.variance)
        temperature = self.base_temp + variation
        
        # Occasionally simulate abnormal readings
        if random.random() < 0.05:
            if random.random() < 0.5:
                temperature = random.uniform(38.5, 40.0)  # Fever
            else:
                temperature = random.uniform(34.0, 35.0)  # Hypothermia
        
        return {
            "sensor_id": self.sensor_id,
            "temperature": round(temperature, 1),
            "unit": "Celsius",
            "timestamp": time.time()
        }
    
    def is_operational(self) -> bool:
        """Check if sensor is operational"""
        return self.initialized


class EmergencyButton(SensorInterface):
    """
    Emergency Button Interface
    """
    
    def __init__(self, pin: int = 2):
        self.pin = pin
        self.initialized = False
        self.pressed = False
        self.last_press_time = 0
        
    def initialize(self) -> bool:
        """Initialize emergency button"""
        try:
            # In real implementation:
            # - Set pin as input with pull-up resistor
            # - Configure interrupt on falling edge
            self.initialized = True
            return True
        except Exception as e:
            print(f"Emergency button initialization failed: {e}")
            return False
    
    def read_data(self) -> Dict[str, Any]:
        """Read button state"""
        if not self.initialized:
            return {"error": "Button not initialized"}
        
        # Simulate button press
        if random.random() < 0.02:  # 2% chance per reading
            self.pressed = True
            self.last_press_time = time.time()
        
        # Reset button after some time
        if self.pressed and (time.time() - self.last_press_time) > 5:
            self.pressed = False
        
        return {
            "pin": self.pin,
            "pressed": self.pressed,
            "timestamp": time.time()
        }
    
    def is_operational(self) -> bool:
        """Check if button is operational"""
        return self.initialized


class PotentiometerSensor(SensorInterface):
    """
    Potentiometer for simulating vital signs
    """
    
    def __init__(self, pin: int = 0):
        self.pin = pin
        self.initialized = False
        self.base_values = {
            "heart_rate": 72,
            "bp_systolic": 120,
            "bp_diastolic": 80
        }
        
    def initialize(self) -> bool:
        """Initialize potentiometer ADC"""
        try:
            # In real implementation:
            # - Initialize ADC
            # - Set reference voltage
            # - Configure sampling rate
            self.initialized = True
            return True
        except Exception as e:
            print(f"Potentiometer initialization failed: {e}")
            return False
    
    def read_data(self) -> Dict[str, Any]:
        """Read potentiometer and convert to vital signs"""
        if not self.initialized:
            return {"error": "Potentiometer not initialized"}
        
        # Simulate ADC reading (0-1023)
        adc_value = random.randint(400, 600)
        
        # Convert to vital signs
        heart_rate = self.base_values["heart_rate"] + random.randint(-10, 15)
        heart_rate = max(60, min(100, heart_rate))
        
        bp_systolic = self.base_values["bp_systolic"] + random.randint(-10, 20)
        bp_diastolic = self.base_values["bp_diastolic"] + random.randint(-5, 10)
        
        # Occasionally simulate abnormal readings
        if random.random() < 0.03:
            if random.random() < 0.5:
                bp_systolic = random.randint(140, 180)
                bp_diastolic = random.randint(90, 110)
            else:
                heart_rate = random.randint(45, 60)
        
        return {
            "pin": self.pin,
            "adc_value": adc_value,
            "heart_rate": heart_rate,
            "bp_systolic": bp_systolic,
            "bp_diastolic": bp_diastolic,
            "timestamp": time.time()
        }
    
    def is_operational(self) -> bool:
        """Check if potentiometer is operational"""
        return self.initialized


class BatteryMonitor(SensorInterface):
    """
    Battery voltage monitoring interface
    """
    
    def __init__(self, pin: int = 1):
        self.pin = pin
        self.initialized = False
        self.battery_level = 100.0
        self.drain_rate = 0.1
        
    def initialize(self) -> bool:
        """Initialize battery monitoring circuit"""
        try:
            # In real implementation:
            # - Initialize ADC for voltage divider
            # - Set reference voltage
            # - Configure voltage divider ratio
            self.initialized = True
            return True
        except Exception as e:
            print(f"Battery monitor initialization failed: {e}")
            return False
    
    def read_data(self) -> Dict[str, Any]:
        """Read battery voltage and level"""
        if not self.initialized:
            return {"error": "Battery monitor not initialized"}
        
        # Simulate battery drain
        self.battery_level -= self.drain_rate
        
        # Simulate solar charging during day
        from datetime import datetime
        current_hour = datetime.now().hour
        if 6 <= current_hour <= 18:
            self.battery_level += 0.2
        
        # Keep within bounds
        self.battery_level = max(0, min(100, self.battery_level))
        
        # Convert to voltage (3.0V to 4.2V range)
        voltage = 3.0 + (self.battery_level / 100) * 1.2
        
        return {
            "pin": self.pin,
            "voltage": round(voltage, 2),
            "level_percent": round(self.battery_level, 1),
            "charging": 6 <= current_hour <= 18,
            "timestamp": time.time()
        }
    
    def is_operational(self) -> bool:
        """Check if battery monitor is operational"""
        return self.initialized


class SensorManager:
    """
    Manages all sensor interfaces
    """
    
    def __init__(self):
        self.sensors = {}
        self.initialized = False
        
    def add_sensor(self, name: str, sensor: SensorInterface):
        """Add a sensor to the manager"""
        self.sensors[name] = sensor
    
    def initialize_all(self) -> bool:
        """Initialize all sensors"""
        success = True
        for name, sensor in self.sensors.items():
            if not sensor.initialize():
                print(f"Failed to initialize {name}")
                success = False
        
        self.initialized = success
        return success
    
    def read_all_sensors(self) -> Dict[str, Any]:
        """Read data from all sensors"""
        if not self.initialized:
            return {"error": "Sensors not initialized"}
        
        readings = {}
        for name, sensor in self.sensors.items():
            if sensor.is_operational():
                readings[name] = sensor.read_data()
            else:
                readings[name] = {"error": "Sensor not operational"}
        
        return readings
    
    def get_sensor_status(self) -> Dict[str, bool]:
        """Get operational status of all sensors"""
        status = {}
        for name, sensor in self.sensors.items():
            status[name] = sensor.is_operational()
        return status


if __name__ == "__main__":
    # Test sensor interfaces
    print("Sensor Interface Test")
    print("====================")
    
    # Create sensor manager
    manager = SensorManager()
    
    # Add sensors
    manager.add_sensor("temperature", TemperatureSensor())
    manager.add_sensor("emergency_button", EmergencyButton())
    manager.add_sensor("potentiometer", PotentiometerSensor())
    manager.add_sensor("battery", BatteryMonitor())
    
    # Initialize all sensors
    if manager.initialize_all():
        print("All sensors initialized successfully")
        
        # Read sensors multiple times
        for i in range(3):
            print(f"\nReading {i+1}:")
            readings = manager.read_all_sensors()
            for sensor_name, data in readings.items():
                print(f"  {sensor_name}: {data}")
            
            time.sleep(1)
    else:
        print("Failed to initialize sensors")
