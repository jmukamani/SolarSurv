"""
Solar-Powered Health Surveillance System - Power Management Module
Handles battery monitoring, solar charging simulation, and power optimization
"""

import time
import random
from typing import Dict, List, Any, Optional
from dataclasses import dataclass
from enum import Enum
from datetime import datetime, timedelta


class PowerMode(Enum):
    """Power management modes"""
    NORMAL = "NORMAL"
    LOW_POWER = "LOW_POWER"
    CRITICAL = "CRITICAL"
    CHARGING = "CHARGING"
    SLEEP = "SLEEP"


class ChargingStatus(Enum):
    """Solar charging status"""
    NO_CHARGING = "NO_CHARGING"
    CHARGING = "CHARGING"
    FULLY_CHARGED = "FULLY_CHARGED"
    FAULT = "FAULT"


@dataclass
class PowerConfig:
    """Power management configuration"""
    # Battery thresholds
    battery_critical: float = 10.0  # %
    battery_low: float = 20.0      # %
    battery_full: float = 95.0     # %
    
    # Power consumption rates (per hour)
    normal_consumption: float = 5.0    # %
    low_power_consumption: float = 2.0 # %
    sleep_consumption: float = 0.5     # %
    
    # Solar charging
    solar_charging_rate: float = 3.0  # % per hour during daylight
    daylight_hours: tuple = (6, 18)    # Start and end hour for daylight
    
    # Sleep settings
    sleep_duration: int = 30  # seconds
    wake_on_interrupt: bool = True
    
    # Power optimization
    enable_adaptive_sampling: bool = True
    low_power_threshold: float = 30.0  # Switch to low power mode below this


class PowerManager:
    """
    Manages power consumption, battery monitoring, and solar charging
    """
    
    def __init__(self, device_id: str = "SolarSurv001"):
        self.device_id = device_id
        self.config = PowerConfig()
        
        # Battery simulation
        self.battery_level = 100.0
        self.battery_voltage = 4.2  # Volts
        self.current_draw = 0.1     # Amperes
        
        # Solar panel simulation
        self.solar_panel_voltage = 0.0
        self.solar_panel_current = 0.0
        self.charging_status = ChargingStatus.NO_CHARGING
        
        # Power mode
        self.current_mode = PowerMode.NORMAL
        self.last_mode_change = time.time()
        
        # Statistics
        self.total_consumption = 0.0
        self.total_charging = 0.0
        self.uptime_hours = 0.0
        self.last_update_time = time.time()
        
        # Power optimization
        self.adaptive_sampling_enabled = True
        self.current_sampling_rate = 30  # seconds
        
    def update_battery_level(self) -> float:
        """Update battery level based on consumption and charging"""
        current_time = time.time()
        time_delta = current_time - self.last_update_time
        hours_elapsed = time_delta / 3600
        
        # Calculate consumption based on current mode
        consumption_rate = self._get_consumption_rate()
        consumption = consumption_rate * hours_elapsed
        
        # Calculate solar charging
        charging_rate = self._get_charging_rate()
        charging = charging_rate * hours_elapsed
        
        # Update battery level
        self.battery_level += charging - consumption
        self.battery_level = max(0, min(100, self.battery_level))
        
        # Update battery voltage (3.0V to 4.2V range)
        self.battery_voltage = 3.0 + (self.battery_level / 100) * 1.2
        
        # Update statistics
        self.total_consumption += consumption
        self.total_charging += charging
        self.uptime_hours += hours_elapsed
        self.last_update_time = current_time
        
        # Update power mode based on battery level
        self._update_power_mode()
        
        return self.battery_level
    
    def _get_consumption_rate(self) -> float:
        """Get current power consumption rate based on mode"""
        if self.current_mode == PowerMode.SLEEP:
            return self.config.sleep_consumption
        elif self.current_mode == PowerMode.LOW_POWER:
            return self.config.low_power_consumption
        else:
            return self.config.normal_consumption
    
    def _get_charging_rate(self) -> float:
        """Get solar charging rate based on time of day"""
        current_hour = datetime.now().hour
        start_hour, end_hour = self.config.daylight_hours
        
        if start_hour <= current_hour <= end_hour:
            # Simulate solar panel output (varies throughout the day)
            if self.battery_level < self.config.battery_full:
                # Peak charging around noon
                peak_hour = (start_hour + end_hour) / 2
                hour_factor = 1.0 - abs(current_hour - peak_hour) / (end_hour - start_hour) * 2
                hour_factor = max(0.1, hour_factor)
                
                charging_rate = self.config.solar_charging_rate * hour_factor
                self.charging_status = ChargingStatus.CHARGING
                return charging_rate
            else:
                self.charging_status = ChargingStatus.FULLY_CHARGED
                return 0.0
        else:
            self.charging_status = ChargingStatus.NO_CHARGING
            return 0.0
    
    def _update_power_mode(self) -> None:
        """Update power mode based on battery level"""
        old_mode = self.current_mode
        
        if self.battery_level <= self.config.battery_critical:
            self.current_mode = PowerMode.CRITICAL
        elif self.battery_level <= self.config.battery_low:
            self.current_mode = PowerMode.LOW_POWER
        elif self.charging_status == ChargingStatus.CHARGING:
            self.current_mode = PowerMode.CHARGING
        else:
            self.current_mode = PowerMode.NORMAL
        
        if old_mode != self.current_mode:
            self.last_mode_change = time.time()
            print(f"Power mode changed: {old_mode.value} -> {self.current_mode.value}")
    
    def get_power_status(self) -> Dict[str, Any]:
        """Get comprehensive power status"""
        return {
            "device_id": self.device_id,
            "battery_level": round(self.battery_level, 1),
            "battery_voltage": round(self.battery_voltage, 2),
            "current_draw": round(self.current_draw, 3),
            "power_mode": self.current_mode.value,
            "charging_status": self.charging_status.value,
            "solar_voltage": round(self.solar_panel_voltage, 2),
            "solar_current": round(self.solar_panel_current, 3),
            "uptime_hours": round(self.uptime_hours, 2),
            "total_consumption": round(self.total_consumption, 2),
            "total_charging": round(self.total_charging, 2),
            "sampling_rate": self.current_sampling_rate
        }
    
    def optimize_sampling_rate(self) -> int:
        """Optimize sampling rate based on battery level and power mode"""
        if not self.adaptive_sampling_enabled:
            return self.current_sampling_rate
        
        if self.current_mode == PowerMode.CRITICAL:
            # Very slow sampling to conserve power
            new_rate = 300  # 5 minutes
        elif self.current_mode == PowerMode.LOW_POWER:
            # Slower sampling
            new_rate = 120  # 2 minutes
        elif self.battery_level < self.config.low_power_threshold:
            # Reduce sampling as battery gets low
            new_rate = 60   # 1 minute
        else:
            # Normal sampling
            new_rate = 30   # 30 seconds
        
        if new_rate != self.current_sampling_rate:
            self.current_sampling_rate = new_rate
            print(f"Sampling rate optimized: {new_rate} seconds")
        
        return self.current_sampling_rate
    
    def enter_sleep_mode(self, duration: Optional[int] = None) -> None:
        """Enter sleep mode to conserve power"""
        sleep_duration = duration or self.config.sleep_duration
        
        print(f"Entering sleep mode for {sleep_duration} seconds")
        self.current_mode = PowerMode.SLEEP
        
        # In real implementation:
        # - Disable unnecessary peripherals
        # - Set CPU to low power mode
        # - Configure wake-up sources
        
        time.sleep(sleep_duration)
        
        # Wake up and update power status
        self.update_battery_level()
        print(f"Woke up from sleep. Battery: {self.battery_level:.1f}%")
    
    def simulate_solar_panel(self) -> Dict[str, float]:
        """Simulate solar panel output"""
        current_hour = datetime.now().hour
        start_hour, end_hour = self.config.daylight_hours
        
        if start_hour <= current_hour <= end_hour:
            # Simulate solar panel characteristics
            peak_voltage = 18.0  # Volts (typical for small solar panel)
            peak_current = 0.5   # Amperes
            
            # Calculate output based on time of day
            peak_hour = (start_hour + end_hour) / 2
            hour_factor = 1.0 - abs(current_hour - peak_hour) / (end_hour - start_hour) * 2
            hour_factor = max(0.1, hour_factor)
            
            # Add some randomness to simulate weather
            weather_factor = random.uniform(0.7, 1.0)
            
            self.solar_panel_voltage = peak_voltage * hour_factor * weather_factor
            self.solar_panel_current = peak_current * hour_factor * weather_factor
            
            # Reduce current if battery is nearly full
            if self.battery_level > self.config.battery_full:
                self.solar_panel_current *= 0.1
        else:
            self.solar_panel_voltage = 0.0
            self.solar_panel_current = 0.0
        
        return {
            "voltage": self.solar_panel_voltage,
            "current": self.solar_panel_current,
            "power": self.solar_panel_voltage * self.solar_panel_current
        }
    
    def get_power_forecast(self, hours: int = 24) -> List[Dict[str, Any]]:
        """Get power consumption forecast"""
        forecast = []
        current_time = datetime.now()
        
        for hour_offset in range(hours):
            forecast_time = current_time + timedelta(hours=hour_offset)
            hour = forecast_time.hour
            
            # Calculate expected consumption
            consumption_rate = self._get_consumption_rate()
            
            # Calculate expected charging
            start_hour, end_hour = self.config.daylight_hours
            if start_hour <= hour <= end_hour:
                peak_hour = (start_hour + end_hour) / 2
                hour_factor = 1.0 - abs(hour - peak_hour) / (end_hour - start_hour) * 2
                hour_factor = max(0.1, hour_factor)
                charging_rate = self.config.solar_charging_rate * hour_factor
            else:
                charging_rate = 0.0
            
            # Calculate net power change
            net_change = charging_rate - consumption_rate
            
            forecast.append({
                "hour": hour,
                "consumption_rate": consumption_rate,
                "charging_rate": charging_rate,
                "net_change": net_change,
                "timestamp": forecast_time.strftime("%Y-%m-%d %H:%M")
            })
        
        return forecast
    
    def check_power_alerts(self) -> List[Dict[str, Any]]:
        """Check for power-related alerts"""
        alerts = []
        
        if self.battery_level <= self.config.battery_critical:
            alerts.append({
                "type": "BATTERY_CRITICAL",
                "severity": "CRITICAL",
                "message": f"Critical battery level: {self.battery_level:.1f}%",
                "value": self.battery_level,
                "threshold": self.config.battery_critical
            })
        elif self.battery_level <= self.config.battery_low:
            alerts.append({
                "type": "BATTERY_LOW",
                "severity": "MEDIUM",
                "message": f"Low battery level: {self.battery_level:.1f}%",
                "value": self.battery_level,
                "threshold": self.config.battery_low
            })
        
        if self.charging_status == ChargingStatus.FAULT:
            alerts.append({
                "type": "CHARGING_FAULT",
                "severity": "HIGH",
                "message": "Solar charging fault detected",
                "value": 0.0,
                "threshold": 1.0
            })
        
        return alerts
    
    def update_config(self, new_config: PowerConfig) -> None:
        """Update power management configuration"""
        self.config = new_config
        print("Power management configuration updated")


if __name__ == "__main__":
    # Test power manager
    print("Power Manager Test")
    print("==================")
    
    power_manager = PowerManager("TestDevice001")
    
    # Simulate a day of operation
    print("Simulating 24 hours of operation...")
    
    for hour in range(24):
        # Update battery level
        battery_level = power_manager.update_battery_level()
        
        # Simulate solar panel
        solar_data = power_manager.simulate_solar_panel()
        
        # Optimize sampling rate
        sampling_rate = power_manager.optimize_sampling_rate()
        
        # Check for alerts
        alerts = power_manager.check_power_alerts()
        
        # Show status every 6 hours
        if hour % 6 == 0:
            status = power_manager.get_power_status()
            print(f"\nHour {hour:2d}:")
            print(f"  Battery: {status['battery_level']:.1f}%")
            print(f"  Mode: {status['power_mode']}")
            print(f"  Charging: {status['charging_status']}")
            print(f"  Solar: {solar_data['voltage']:.1f}V, {solar_data['current']:.2f}A")
            print(f"  Sampling: {sampling_rate}s")
            
            if alerts:
                for alert in alerts:
                    print(f"  ALERT: {alert['message']}")
        
        # Simulate time passing
        time.sleep(0.1)  # 0.1 seconds = 1 hour in simulation
    
    # Show final statistics
    print("\nFinal Statistics:")
    final_status = power_manager.get_power_status()
    for key, value in final_status.items():
        print(f"  {key}: {value}")
    
    # Show power forecast
    print("\n24-hour Power Forecast:")
    forecast = power_manager.get_power_forecast(24)
    for hour_data in forecast[::6]:  # Every 6 hours
        print(f"  {hour_data['timestamp']}: Net {hour_data['net_change']:+.1f}%/hr")
    
    print("\nPower manager test completed")
