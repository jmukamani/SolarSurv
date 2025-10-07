"""
Solar-Powered Health Surveillance System - Main Application
Main application loop that coordinates all system components
"""

import time
import sys
import traceback
from typing import Dict, List, Any, Optional
from datetime import datetime

# Import all system components
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.sensors.sensor_interface import SensorManager, TemperatureSensor, EmergencyButton, PotentiometerSensor, BatteryMonitor
from src.alerts.threshold_checker import ThresholdChecker, AlertType, AlertSeverity
from src.alerts.local_alerts import AlertManager
from src.alerts.sms_handler import SMSManager
from src.communication.lora_handler import LoRaManager
from src.storage.data_logger import DataLogger
from src.power.power_manager import PowerManager
from src.config.config_manager import ConfigManager


class HealthSurveillanceSystem:
    """
    Main health surveillance system coordinator
    """
    
    def __init__(self, device_id: str = "SolarSurv001"):
        self.device_id = device_id
        self.running = False
        self.start_time = None
        
        # Initialize components
        self.config_manager = ConfigManager()
        self.sensor_manager = SensorManager()
        self.threshold_checker = ThresholdChecker(device_id)
        self.alert_manager = AlertManager()
        self.sms_manager = SMSManager(device_id)
        self.lora_manager = LoRaManager(device_id)
        self.data_logger = DataLogger(device_id)
        self.power_manager = PowerManager(device_id)
        
        # System state
        self.last_sensor_reading = None
        self.last_alert_time = 0
        self.system_errors = []
        self.performance_stats = {
            "total_readings": 0,
            "total_alerts": 0,
            "uptime_hours": 0,
            "last_reading_time": 0
        }
        
    def initialize(self) -> bool:
        """Initialize all system components"""
        try:
            print("Initializing Health Surveillance System...")
            print("=" * 50)
            
            # Load configuration
            print("Loading configuration...")
            self.config_manager.load_config()
            config_summary = self.config_manager.get_config_summary()
            print(f"Device: {config_summary['device_name']} ({config_summary['device_id']})")
            print(f"Location: {config_summary['location']}")
            
            # Initialize sensors
            print("\nInitializing sensors...")
            self._initialize_sensors()
            
            # Initialize communication modules
            print("\nInitializing communication modules...")
            self._initialize_communication()
            
            # Initialize power management
            print("\nInitializing power management...")
            self.power_manager.update_config(self.config_manager.config.power)
            
            # Initialize data logging
            print("\nInitializing data logging...")
            self.data_logger.log_system_event("SYSTEM_STARTUP", {
                "device_id": self.device_id,
                "timestamp": datetime.now().strftime("%Y%m%d_%H%M%S"),
                "config_version": self.config_manager.config.config_version
            })
            
            # Set normal status
            self.alert_manager.set_normal_status("System initialized successfully")
            
            print("\nSystem initialization completed successfully!")
            return True
            
        except Exception as e:
            print(f"System initialization failed: {e}")
            self._log_error("INITIALIZATION_ERROR", str(e))
            return False
    
    def _initialize_sensors(self) -> None:
        """Initialize sensor components"""
        config = self.config_manager.config.sensors
        
        # Add sensors based on configuration
        if config.temp_sensor_enabled:
            temp_sensor = TemperatureSensor(config.temp_sensor_id)
            self.sensor_manager.add_sensor("temperature", temp_sensor)
        
        if config.emergency_button_enabled:
            emergency_button = EmergencyButton(config.emergency_button_pin)
            self.sensor_manager.add_sensor("emergency_button", emergency_button)
        
        if config.potentiometer_enabled:
            potentiometer = PotentiometerSensor(config.potentiometer_pin)
            self.sensor_manager.add_sensor("potentiometer", potentiometer)
        
        if config.battery_monitor_enabled:
            battery_monitor = BatteryMonitor(config.battery_monitor_pin)
            self.sensor_manager.add_sensor("battery", battery_monitor)
        
        # Initialize all sensors
        if self.sensor_manager.initialize_all():
            print("All sensors initialized successfully")
        else:
            print("Some sensors failed to initialize")
    
    def _initialize_communication(self) -> None:
        """Initialize communication modules"""
        config = self.config_manager.config.communication
        
        # Initialize SMS
        if config.sms_enabled and self.config_manager.config.alerts.sms_enabled:
            if self.sms_manager.initialize():
                print("SMS manager initialized")
            else:
                print("SMS manager initialization failed")
        
        # Initialize LoRa
        if config.lora_enabled and self.config_manager.config.alerts.lora_enabled:
            if self.lora_manager.initialize():
                print("LoRa manager initialized")
            else:
                print("LoRa manager initialization failed")
    
    def run(self) -> None:
        """Main application loop"""
        if not self.initialize():
            print("Failed to initialize system. Exiting.")
            return
        
        self.running = True
        self.start_time = time.time()
        
        print(f"\nStarting Health Surveillance System...")
        print(f"Device ID: {self.device_id}")
        print(f"Start time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("Press Ctrl+C to stop\n")
        
        try:
            while self.running:
                self._main_loop_iteration()
                
        except KeyboardInterrupt:
            print("\nShutdown requested by user")
        except Exception as e:
            print(f"\nUnexpected error in main loop: {e}")
            self._log_error("MAIN_LOOP_ERROR", str(e))
        finally:
            self.shutdown()
    
    def _main_loop_iteration(self) -> None:
        """Single iteration of the main loop"""
        try:
            # Update power management
            battery_level = self.power_manager.update_battery_level()
            
            # Check for power alerts
            power_alerts = self.power_manager.check_power_alerts()
            for alert in power_alerts:
                self._handle_alert(alert)
            
            # Optimize sampling rate based on power
            sampling_rate = self.power_manager.optimize_sampling_rate()
            
            # Read sensors
            sensor_readings = self.sensor_manager.read_all_sensors()
            self.last_sensor_reading = sensor_readings
            
            # Log sensor data
            self.data_logger.log_sensor_reading(sensor_readings)
            self.performance_stats["total_readings"] += 1
            self.performance_stats["last_reading_time"] = time.time()
            
            # Check thresholds and generate alerts
            alerts = self.threshold_checker.check_all_thresholds(sensor_readings)
            
            # Handle alerts
            for alert in alerts:
                self._handle_alert({
                    "alert_type": alert.alert_type.value,
                    "severity": alert.severity.value,
                    "message": alert.message,
                    "value": alert.value,
                    "threshold": alert.threshold,
                    "timestamp": alert.timestamp,
                    "device_id": alert.device_id,
                    "battery_level": battery_level
                })
            
            # Update local display
            self.alert_manager.update_sensor_display(sensor_readings)
            
            # Process communication
            self._process_communication()
            
            # Maintain network connectivity
            if self.config_manager.config.communication.lora_enabled:
                self.lora_manager.maintain_network()
            
            # Update performance statistics
            self._update_performance_stats()
            
            # Sleep based on optimized sampling rate
            time.sleep(sampling_rate)
            
        except Exception as e:
            print(f"Error in main loop iteration: {e}")
            self._log_error("LOOP_ITERATION_ERROR", str(e))
            time.sleep(5)  # Wait before retrying
    
    def _handle_alert(self, alert_data: Dict[str, Any]) -> None:
        """Handle an alert by triggering appropriate responses"""
        try:
            alert_type = alert_data.get("alert_type", "UNKNOWN")
            severity = alert_data.get("severity", "MEDIUM")
            message = alert_data.get("message", "Alert triggered")
            
            print(f"ALERT: {severity} - {alert_type} - {message}")
            
            # Update performance stats
            self.performance_stats["total_alerts"] += 1
            self.last_alert_time = time.time()
            
            # Log alert
            self.data_logger.log_alert(alert_data)
            
            # Trigger local alerts
            if self.config_manager.config.alerts.local_alerts_enabled:
                self.alert_manager.handle_alert(alert_data)
            
            # Send SMS alert
            if (self.config_manager.config.alerts.sms_enabled and 
                self.config_manager.config.communication.sms_enabled):
                self.sms_manager.send_alert(alert_data)
            
            # Send LoRa alert
            if (self.config_manager.config.alerts.lora_enabled and 
                self.config_manager.config.communication.lora_enabled):
                self.lora_manager.send_alert(alert_data)
            
        except Exception as e:
            print(f"Error handling alert: {e}")
            self._log_error("ALERT_HANDLING_ERROR", str(e))
    
    def _process_communication(self) -> None:
        """Process communication modules"""
        try:
            # Process SMS queue
            if self.config_manager.config.communication.sms_enabled:
                self.sms_manager.process_queue()
            
            # Process LoRa messages
            if self.config_manager.config.communication.lora_enabled:
                lora_alerts = self.lora_manager.process_messages()
                for alert in lora_alerts:
                    print(f"LoRa alert received: {alert}")
            
        except Exception as e:
            print(f"Error processing communication: {e}")
            self._log_error("COMMUNICATION_ERROR", str(e))
    
    def _update_performance_stats(self) -> None:
        """Update system performance statistics"""
        if self.start_time:
            self.performance_stats["uptime_hours"] = (time.time() - self.start_time) / 3600
    
    def _log_error(self, error_type: str, error_message: str) -> None:
        """Log system error"""
        error_info = {
            "error_type": error_type,
            "error_message": error_message,
            "timestamp": datetime.now().strftime("%Y%m%d_%H%M%S"),
            "traceback": traceback.format_exc()
        }
        
        self.system_errors.append(error_info)
        self.data_logger.log_system_event("SYSTEM_ERROR", error_info)
        
        # Keep only last 100 errors
        if len(self.system_errors) > 100:
            self.system_errors = self.system_errors[-100:]
    
    def get_system_status(self) -> Dict[str, Any]:
        """Get comprehensive system status"""
        return {
            "device_id": self.device_id,
            "running": self.running,
            "uptime_hours": self.performance_stats["uptime_hours"],
            "total_readings": self.performance_stats["total_readings"],
            "total_alerts": self.performance_stats["total_alerts"],
            "last_reading_time": self.performance_stats["last_reading_time"],
            "last_alert_time": self.last_alert_time,
            "system_errors": len(self.system_errors),
            "sensor_status": self.sensor_manager.get_sensor_status(),
            "power_status": self.power_manager.get_power_status(),
            "alert_summary": self.threshold_checker.get_alert_summary(),
            "data_logger_stats": self.data_logger.get_statistics(),
            "config_summary": self.config_manager.get_config_summary()
        }
    
    def shutdown(self) -> None:
        """Gracefully shutdown the system"""
        print("\nShutting down Health Surveillance System...")
        
        try:
            # Log shutdown event
            self.data_logger.log_system_event("SYSTEM_SHUTDOWN", {
                "device_id": self.device_id,
                "uptime_hours": self.performance_stats["uptime_hours"],
                "total_readings": self.performance_stats["total_readings"],
                "total_alerts": self.performance_stats["total_alerts"],
                "timestamp": datetime.now().strftime("%Y%m%d_%H%M%S")
            })
            
            # Stop local alerts
            self.alert_manager.local_alerts.stop_alert()
            
            # Close data logger
            self.data_logger.close()
            
            # Save configuration
            self.config_manager.save_config()
            
            print("System shutdown completed")
            
        except Exception as e:
            print(f"Error during shutdown: {e}")
    
    def emergency_shutdown(self) -> None:
        """Emergency shutdown for critical situations"""
        print("EMERGENCY SHUTDOWN INITIATED!")
        
        try:
            # Stop all alerts immediately
            self.alert_manager.local_alerts.stop_alert()
            
            # Log emergency shutdown
            self.data_logger.log_system_event("EMERGENCY_SHUTDOWN", {
                "device_id": self.device_id,
                "timestamp": datetime.now().strftime("%Y%m%d_%H%M%S"),
                "reason": "Emergency shutdown requested"
            })
            
            # Close data logger
            self.data_logger.close()
            
            self.running = False
            
        except Exception as e:
            print(f"Error during emergency shutdown: {e}")


def main():
    """Main entry point"""
    print("Solar-Powered Health Surveillance System")
    print("========================================")
    
    # Get device ID from command line or use default
    device_id = sys.argv[1] if len(sys.argv) > 1 else "SolarSurv001"
    
    # Create and run system
    system = HealthSurveillanceSystem(device_id)
    
    try:
        system.run()
    except Exception as e:
        print(f"Fatal error: {e}")
        system.emergency_shutdown()
        sys.exit(1)


if __name__ == "__main__":
    main()
