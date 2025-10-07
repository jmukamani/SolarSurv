"""
Solar-Powered Health Surveillance System - Configuration Management Module
Handles system configuration, parameter management, and settings persistence
"""

import json
import os
import time
from typing import Dict, List, Any, Optional, Union
from dataclasses import dataclass, asdict
from datetime import datetime


@dataclass
class DeviceConfig:
    """Device configuration parameters"""
    device_id: str = "SolarSurv001"
    device_name: str = "Health Surveillance Device"
    location: str = "Rural Clinic"
    firmware_version: str = "1.0.0"
    hardware_version: str = "v1.0"
    installation_date: str = ""


@dataclass
class SensorConfig:
    """Sensor configuration parameters"""
    # Temperature sensor
    temp_sensor_enabled: bool = True
    temp_sensor_id: str = "DS18B20_001"
    temp_reading_interval: int = 30  # seconds
    
    # Emergency button
    emergency_button_enabled: bool = True
    emergency_button_pin: int = 2
    
    # Potentiometer
    potentiometer_enabled: bool = True
    potentiometer_pin: int = 0
    
    # Battery monitor
    battery_monitor_enabled: bool = True
    battery_monitor_pin: int = 1


@dataclass
class ThresholdConfig:
    """Threshold configuration parameters"""
    # Temperature thresholds (°C)
    temp_max: float = 38.5
    temp_min: float = 35.0
    
    # Heart rate thresholds (bpm)
    heart_rate_max: int = 100
    heart_rate_min: int = 60
    
    # Blood pressure thresholds (mmHg)
    bp_systolic_max: int = 140
    bp_systolic_min: int = 90
    bp_diastolic_max: int = 90
    bp_diastolic_min: int = 60
    
    # Battery thresholds (%)
    battery_low: float = 20.0
    battery_critical: float = 10.0


@dataclass
class AlertConfig:
    """Alert configuration parameters"""
    # Local alerts
    local_alerts_enabled: bool = True
    led_enabled: bool = True
    buzzer_enabled: bool = True
    oled_display_enabled: bool = True
    
    # SMS alerts
    sms_enabled: bool = True
    sms_recipients: List[str] = None
    
    # LoRa alerts
    lora_enabled: bool = True
    lora_forwarding: bool = True
    
    # Alert escalation
    escalation_delay: int = 300  # seconds
    max_alerts_per_hour: int = 10
    
    def __post_init__(self):
        if self.sms_recipients is None:
            self.sms_recipients = ["+1234567890"]


@dataclass
class PowerConfig:
    """Power management configuration"""
    # Battery thresholds
    battery_critical: float = 10.0
    battery_low: float = 20.0
    battery_full: float = 95.0
    
    # Power consumption rates (% per hour)
    normal_consumption: float = 5.0
    low_power_consumption: float = 2.0
    sleep_consumption: float = 0.5
    
    # Solar charging
    solar_charging_rate: float = 3.0
    daylight_hours: tuple = (6, 18)
    
    # Sleep settings
    sleep_duration: int = 30
    wake_on_interrupt: bool = True
    
    # Power optimization
    enable_adaptive_sampling: bool = True
    low_power_threshold: float = 30.0


@dataclass
class CommunicationConfig:
    """Communication configuration"""
    # SMS settings
    sms_enabled: bool = True
    sms_retry_count: int = 3
    sms_retry_delay: int = 30
    
    # LoRa settings
    lora_enabled: bool = True
    lora_frequency: float = 915.0
    lora_spreading_factor: int = 7
    lora_bandwidth: int = 125
    lora_tx_power: int = 14
    
    # Network settings
    heartbeat_interval: int = 60
    neighbor_timeout: int = 300


@dataclass
class LoggingConfig:
    """Data logging configuration"""
    # SD card settings
    sd_card_enabled: bool = True
    log_directory: str = "logs"
    max_file_size: int = 1024 * 1024  # 1MB
    
    # Circular buffer settings
    sensor_buffer_size: int = 100
    alert_buffer_size: int = 50
    system_buffer_size: int = 25
    
    # Log retention
    max_log_files: int = 10
    compression_enabled: bool = True


@dataclass
class SystemConfig:
    """Complete system configuration"""
    device: DeviceConfig
    sensors: SensorConfig
    thresholds: ThresholdConfig
    alerts: AlertConfig
    power: PowerConfig
    communication: CommunicationConfig
    logging: LoggingConfig
    
    # Metadata
    config_version: str = "1.0"
    last_updated: str = ""
    config_hash: str = ""


class ConfigManager:
    """
    Manages system configuration and settings
    """
    
    def __init__(self, config_file: str = "config.json"):
        self.config_file = config_file
        self.config = self._load_default_config()
        self.config_lock = False
        
    def _load_default_config(self) -> SystemConfig:
        """Load default configuration"""
        return SystemConfig(
            device=DeviceConfig(),
            sensors=SensorConfig(),
            thresholds=ThresholdConfig(),
            alerts=AlertConfig(),
            power=PowerConfig(),
            communication=CommunicationConfig(),
            logging=LoggingConfig()
        )
    
    def load_config(self) -> bool:
        """Load configuration from file"""
        try:
            if os.path.exists(self.config_file):
                with open(self.config_file, 'r') as f:
                    config_data = json.load(f)
                
                # Convert to SystemConfig object
                self.config = self._dict_to_config(config_data)
                print(f"Configuration loaded from {self.config_file}")
                return True
            else:
                print(f"Config file {self.config_file} not found, using defaults")
                return False
                
        except Exception as e:
            print(f"Failed to load configuration: {e}")
            return False
    
    def save_config(self) -> bool:
        """Save configuration to file"""
        try:
            if self.config_lock:
                print("Configuration is locked, cannot save")
                return False
            
            # Update metadata
            self.config.last_updated = datetime.now().strftime("%Y%m%d_%H%M%S")
            self.config.config_hash = self._calculate_config_hash()
            
            # Convert to dictionary
            config_dict = self._config_to_dict(self.config)
            
            # Save to file
            with open(self.config_file, 'w') as f:
                json.dump(config_dict, f, indent=2)
            
            print(f"Configuration saved to {self.config_file}")
            return True
            
        except Exception as e:
            print(f"Failed to save configuration: {e}")
            return False
    
    def _config_to_dict(self, config: SystemConfig) -> Dict[str, Any]:
        """Convert SystemConfig to dictionary"""
        config_dict = {}
        
        # Convert each config section
        config_dict['device'] = asdict(config.device)
        config_dict['sensors'] = asdict(config.sensors)
        config_dict['thresholds'] = asdict(config.thresholds)
        config_dict['alerts'] = asdict(config.alerts)
        config_dict['power'] = asdict(config.power)
        config_dict['communication'] = asdict(config.communication)
        config_dict['logging'] = asdict(config.logging)
        
        # Add metadata
        config_dict['config_version'] = config.config_version
        config_dict['last_updated'] = config.last_updated
        config_dict['config_hash'] = config.config_hash
        
        return config_dict
    
    def _dict_to_config(self, config_dict: Dict[str, Any]) -> SystemConfig:
        """Convert dictionary to SystemConfig"""
        return SystemConfig(
            device=DeviceConfig(**config_dict.get('device', {})),
            sensors=SensorConfig(**config_dict.get('sensors', {})),
            thresholds=ThresholdConfig(**config_dict.get('thresholds', {})),
            alerts=AlertConfig(**config_dict.get('alerts', {})),
            power=PowerConfig(**config_dict.get('power', {})),
            communication=CommunicationConfig(**config_dict.get('communication', {})),
            logging=LoggingConfig(**config_dict.get('logging', {})),
            config_version=config_dict.get('config_version', '1.0'),
            last_updated=config_dict.get('last_updated', ''),
            config_hash=config_dict.get('config_hash', '')
        )
    
    def _calculate_config_hash(self) -> str:
        """Calculate hash of configuration for integrity checking"""
        import hashlib
        
        config_str = json.dumps(self._config_to_dict(self.config), sort_keys=True)
        return hashlib.md5(config_str.encode()).hexdigest()
    
    def update_device_config(self, **kwargs) -> bool:
        """Update device configuration"""
        try:
            for key, value in kwargs.items():
                if hasattr(self.config.device, key):
                    setattr(self.config.device, key, value)
                else:
                    print(f"Unknown device config parameter: {key}")
                    return False
            
            print("Device configuration updated")
            return True
            
        except Exception as e:
            print(f"Failed to update device config: {e}")
            return False
    
    def update_threshold_config(self, **kwargs) -> bool:
        """Update threshold configuration"""
        try:
            for key, value in kwargs.items():
                if hasattr(self.config.thresholds, key):
                    setattr(self.config.thresholds, key, value)
                else:
                    print(f"Unknown threshold config parameter: {key}")
                    return False
            
            print("Threshold configuration updated")
            return True
            
        except Exception as e:
            print(f"Failed to update threshold config: {e}")
            return False
    
    def update_alert_config(self, **kwargs) -> bool:
        """Update alert configuration"""
        try:
            for key, value in kwargs.items():
                if hasattr(self.config.alerts, key):
                    setattr(self.config.alerts, key, value)
                else:
                    print(f"Unknown alert config parameter: {key}")
                    return False
            
            print("Alert configuration updated")
            return True
            
        except Exception as e:
            print(f"Failed to update alert config: {e}")
            return False
    
    def add_sms_recipient(self, phone_number: str) -> bool:
        """Add SMS recipient"""
        if phone_number not in self.config.alerts.sms_recipients:
            self.config.alerts.sms_recipients.append(phone_number)
            print(f"Added SMS recipient: {phone_number}")
            return True
        else:
            print(f"SMS recipient already exists: {phone_number}")
            return False
    
    def remove_sms_recipient(self, phone_number: str) -> bool:
        """Remove SMS recipient"""
        if phone_number in self.config.alerts.sms_recipients:
            self.config.alerts.sms_recipients.remove(phone_number)
            print(f"Removed SMS recipient: {phone_number}")
            return True
        else:
            print(f"SMS recipient not found: {phone_number}")
            return False
    
    def get_config_summary(self) -> Dict[str, Any]:
        """Get configuration summary"""
        return {
            "device_id": self.config.device.device_id,
            "device_name": self.config.device.device_name,
            "location": self.config.device.location,
            "firmware_version": self.config.device.firmware_version,
            "config_version": self.config.config_version,
            "last_updated": self.config.last_updated,
            "config_hash": self.config.config_hash,
            "enabled_features": {
                "temperature_sensor": self.config.sensors.temp_sensor_enabled,
                "emergency_button": self.config.sensors.emergency_button_enabled,
                "potentiometer": self.config.sensors.potentiometer_enabled,
                "battery_monitor": self.config.sensors.battery_monitor_enabled,
                "local_alerts": self.config.alerts.local_alerts_enabled,
                "sms_alerts": self.config.alerts.sms_enabled,
                "lora_alerts": self.config.alerts.lora_enabled,
                "sd_card_logging": self.config.logging.sd_card_enabled
            },
            "thresholds": {
                "temp_max": self.config.thresholds.temp_max,
                "temp_min": self.config.thresholds.temp_min,
                "heart_rate_max": self.config.thresholds.heart_rate_max,
                "heart_rate_min": self.config.thresholds.heart_rate_min,
                "battery_low": self.config.thresholds.battery_low,
                "battery_critical": self.config.thresholds.battery_critical
            },
            "sms_recipients": self.config.alerts.sms_recipients,
            "power_optimization": self.config.power.enable_adaptive_sampling
        }
    
    def validate_config(self) -> List[str]:
        """Validate configuration and return list of issues"""
        issues = []
        
        # Validate device ID
        if not self.config.device.device_id or len(self.config.device.device_id) < 3:
            issues.append("Device ID must be at least 3 characters")
        
        # Validate thresholds
        if self.config.thresholds.temp_max <= self.config.thresholds.temp_min:
            issues.append("Temperature max must be greater than min")
        
        if self.config.thresholds.heart_rate_max <= self.config.thresholds.heart_rate_min:
            issues.append("Heart rate max must be greater than min")
        
        if self.config.thresholds.battery_low <= self.config.thresholds.battery_critical:
            issues.append("Battery low threshold must be greater than critical")
        
        # Validate SMS recipients
        for recipient in self.config.alerts.sms_recipients:
            if not recipient.startswith('+') or len(recipient) < 10:
                issues.append(f"Invalid SMS recipient format: {recipient}")
        
        # Validate power settings
        if self.config.power.normal_consumption <= 0:
            issues.append("Normal power consumption must be positive")
        
        if self.config.power.sleep_consumption >= self.config.power.normal_consumption:
            issues.append("Sleep consumption must be less than normal consumption")
        
        return issues
    
    def reset_to_defaults(self) -> bool:
        """Reset configuration to defaults"""
        try:
            self.config = self._load_default_config()
            print("Configuration reset to defaults")
            return True
        except Exception as e:
            print(f"Failed to reset configuration: {e}")
            return False
    
    def lock_config(self) -> None:
        """Lock configuration to prevent changes"""
        self.config_lock = True
        print("Configuration locked")
    
    def unlock_config(self) -> None:
        """Unlock configuration to allow changes"""
        self.config_lock = False
        print("Configuration unlocked")
    
    def export_config(self, filename: str) -> bool:
        """Export configuration to file"""
        try:
            config_dict = self._config_to_dict(self.config)
            with open(filename, 'w') as f:
                json.dump(config_dict, f, indent=2)
            print(f"Configuration exported to {filename}")
            return True
        except Exception as e:
            print(f"Failed to export configuration: {e}")
            return False
    
    def import_config(self, filename: str) -> bool:
        """Import configuration from file"""
        try:
            with open(filename, 'r') as f:
                config_data = json.load(f)
            
            self.config = self._dict_to_config(config_data)
            print(f"Configuration imported from {filename}")
            return True
        except Exception as e:
            print(f"Failed to import configuration: {e}")
            return False


if __name__ == "__main__":
    # Test configuration manager
    print("Configuration Manager Test")
    print("==========================")
    
    config_manager = ConfigManager("test_config.json")
    
    # Load default configuration
    print("Loading default configuration...")
    config_manager.load_config()
    
    # Show current configuration
    summary = config_manager.get_config_summary()
    print(f"\nCurrent Configuration:")
    print(f"  Device ID: {summary['device_id']}")
    print(f"  Device Name: {summary['device_name']}")
    print(f"  Location: {summary['location']}")
    print(f"  Enabled Features: {summary['enabled_features']}")
    print(f"  Thresholds: {summary['thresholds']}")
    
    # Update some configuration
    print("\nUpdating configuration...")
    config_manager.update_device_config(
        device_name="Test Health Monitor",
        location="Test Clinic"
    )
    
    config_manager.update_threshold_config(
        temp_max=39.0,
        temp_min=35.5
    )
    
    config_manager.add_sms_recipient("+9876543210")
    
    # Validate configuration
    print("\nValidating configuration...")
    issues = config_manager.validate_config()
    if issues:
        print("Configuration issues found:")
        for issue in issues:
            print(f"  - {issue}")
    else:
        print("Configuration is valid")
    
    # Save configuration
    print("\nSaving configuration...")
    config_manager.save_config()
    
    # Export configuration
    print("\nExporting configuration...")
    config_manager.export_config("exported_config.json")
    
    # Show final summary
    final_summary = config_manager.get_config_summary()
    print(f"\nFinal Configuration:")
    print(f"  Device Name: {final_summary['device_name']}")
    print(f"  Location: {final_summary['location']}")
    print(f"  Temp Max: {final_summary['thresholds']['temp_max']}")
    print(f"  SMS Recipients: {final_summary['sms_recipients']}")
    
    print("\nConfiguration manager test completed")
