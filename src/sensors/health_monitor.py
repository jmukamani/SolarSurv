"""
Solar-Powered Health Surveillance System - Sensor Monitoring Module
Monitors critical health indicators including temperature, emergency alerts, and simulated vitals.
"""

import time
import random
import json
from typing import Dict, Any, Optional
from dataclasses import dataclass
from datetime import datetime


@dataclass
class SensorReading:
    """Data class for sensor readings"""
    timestamp: str
    temperature: float
    emergency_pressed: bool
    simulated_heart_rate: int
    simulated_blood_pressure_systolic: int
    simulated_blood_pressure_diastolic: int
    battery_level: float
    device_id: str


class HealthMonitor:
    """
    Main health monitoring class that simulates sensor readings
    In a real implementation, this would interface with actual hardware sensors
    """
    
    def __init__(self, device_id: str = "SolarSurv001"):
        self.device_id = device_id
        self.last_reading_time = 0
        self.reading_interval = 30  # seconds
        
        # Simulated sensor states
        self.base_temperature = 36.5  # Normal body temperature
        self.temperature_variance = 0.5
        self.emergency_button_pressed = False
        self.heart_rate_base = 72
        self.bp_systolic_base = 120
        self.bp_diastolic_base = 80
        
        # Battery simulation
        self.battery_level = 100.0
        self.battery_drain_rate = 0.1  # % per reading cycle
        
    def read_temperature(self) -> float:
        """
        Simulate temperature sensor reading (DS18B20)
        In real implementation: return actual sensor value
        """
        # Simulate temperature variations
        variation = random.uniform(-self.temperature_variance, self.temperature_variance)
        temperature = self.base_temperature + variation
        
        # Occasionally simulate fever or hypothermia for testing
        if random.random() < 0.05:  # 5% chance of abnormal reading
            if random.random() < 0.5:
                temperature = random.uniform(38.5, 40.0)  # Fever
            else:
                temperature = random.uniform(34.0, 35.0)  # Hypothermia
                
        return round(temperature, 1)
    
    def check_emergency_button(self) -> bool:
        """
        Check emergency button state
        In real implementation: read digital pin state
        """
        # Simulate occasional emergency button press for testing
        if random.random() < 0.02:  # 2% chance per reading
            self.emergency_button_pressed = True
            return True
        
        # Reset emergency button after some time
        if self.emergency_button_pressed and random.random() < 0.1:
            self.emergency_button_pressed = False
            
        return self.emergency_button_pressed
    
    def read_potentiometer_vitals(self) -> Dict[str, int]:
        """
        Simulate vital signs using potentiometer readings
        In real implementation: read analog values and convert to vitals
        """
        # Simulate heart rate (60-100 bpm)
        heart_rate = self.heart_rate_base + random.randint(-10, 15)
        heart_rate = max(60, min(100, heart_rate))
        
        # Simulate blood pressure
        bp_systolic = self.bp_systolic_base + random.randint(-10, 20)
        bp_diastolic = self.bp_diastolic_base + random.randint(-5, 10)
        
        # Occasionally simulate abnormal readings
        if random.random() < 0.03:  # 3% chance
            if random.random() < 0.5:
                # High blood pressure
                bp_systolic = random.randint(140, 180)
                bp_diastolic = random.randint(90, 110)
            else:
                # Low heart rate
                heart_rate = random.randint(45, 60)
        
        return {
            "heart_rate": heart_rate,
            "bp_systolic": bp_systolic,
            "bp_diastolic": bp_diastolic
        }
    
    def check_battery_level(self) -> float:
        """
        Simulate battery level monitoring
        In real implementation: read voltage divider circuit
        """
        # Gradually drain battery
        self.battery_level -= self.battery_drain_rate
        
        # Simulate solar charging during day hours
        current_hour = datetime.now().hour
        if 6 <= current_hour <= 18:  # Daytime hours
            self.battery_level += 0.2  # Solar charging
            
        # Keep battery level within bounds
        self.battery_level = max(0, min(100, self.battery_level))
        
        return round(self.battery_level, 1)
    
    def read_all_sensors(self) -> SensorReading:
        """
        Read all sensors and return comprehensive reading
        """
        current_time = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # Read all sensor values
        temperature = self.read_temperature()
        emergency_pressed = self.check_emergency_button()
        vitals = self.read_potentiometer_vitals()
        battery_level = self.check_battery_level()
        
        return SensorReading(
            timestamp=current_time,
            temperature=temperature,
            emergency_pressed=emergency_pressed,
            simulated_heart_rate=vitals["heart_rate"],
            simulated_blood_pressure_systolic=vitals["bp_systolic"],
            simulated_blood_pressure_diastolic=vitals["bp_diastolic"],
            battery_level=battery_level,
            device_id=self.device_id
        )
    
    def should_take_reading(self) -> bool:
        """
        Check if it's time to take a new reading
        """
        current_time = time.time()
        return (current_time - self.last_reading_time) >= self.reading_interval
    
    def update_reading_time(self):
        """Update the last reading time"""
        self.last_reading_time = time.time()
    
    def get_sensor_status(self) -> Dict[str, Any]:
        """
        Get current status of all sensors
        """
        return {
            "device_id": self.device_id,
            "last_reading_time": self.last_reading_time,
            "reading_interval": self.reading_interval,
            "battery_level": self.battery_level,
            "emergency_button_pressed": self.emergency_button_pressed,
            "sensors_operational": True  # In real implementation, check actual sensor status
        }


class SensorInterface:
    """
    Hardware abstraction layer for sensor communication
    This would contain actual hardware interface code for Arduino/ESP32
    """
    
    def __init__(self):
        self.sensors_initialized = False
        
    def initialize_sensors(self) -> bool:
        """
        Initialize all connected sensors
        Returns True if successful, False otherwise
        """
        try:
            # In real implementation:
            # - Initialize DS18B20 temperature sensor
            # - Set up emergency button pin
            # - Configure potentiometer ADC
            # - Initialize battery monitoring circuit
            
            self.sensors_initialized = True
            return True
        except Exception as e:
            print(f"Sensor initialization failed: {e}")
            return False
    
    def read_digital_pin(self, pin: int) -> bool:
        """
        Read digital pin state (for emergency button)
        """
        # In real implementation: return GPIO pin state
        return False
    
    def read_analog_pin(self, pin: int) -> int:
        """
        Read analog pin value (for potentiometer)
        """
        # In real implementation: return ADC value
        return 512  # Mid-range value
    
    def read_temperature_sensor(self, sensor_id: str) -> float:
        """
        Read DS18B20 temperature sensor
        """
        # In real implementation: use OneWire library
        return 36.5
    
    def read_battery_voltage(self) -> float:
        """
        Read battery voltage through voltage divider
        """
        # In real implementation: read ADC and convert to voltage
        return 3.7  # Typical Li-ion voltage


if __name__ == "__main__":
    # Test the health monitor
    monitor = HealthMonitor("TestDevice001")
    
    print("Health Monitor Test")
    print("==================")
    
    for i in range(5):
        reading = monitor.read_all_sensors()
        print(f"\nReading {i+1}:")
        print(f"  Temperature: {reading.temperature}°C")
        print(f"  Emergency: {reading.emergency_pressed}")
        print(f"  Heart Rate: {reading.simulated_heart_rate} bpm")
        print(f"  Blood Pressure: {reading.simulated_blood_pressure_systolic}/{reading.simulated_blood_pressure_diastolic}")
        print(f"  Battery: {reading.battery_level}%")
        print(f"  Timestamp: {reading.timestamp}")
        
        time.sleep(1)
