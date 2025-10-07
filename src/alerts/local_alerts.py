"""
Solar-Powered Health Surveillance System - Local Alert System
Handles LED indicators, buzzer patterns, and OLED display for local alerts
"""

import time
import threading
from typing import Dict, List, Any, Optional
from enum import Enum
from dataclasses import dataclass


class AlertPattern(Enum):
    """Alert patterns for LED and buzzer"""
    NORMAL = "NORMAL"
    SLOW_BLINK = "SLOW_BLINK"
    FAST_BLINK = "FAST_BLINK"
    CONTINUOUS = "CONTINUOUS"
    SOS = "SOS"


class LEDColor(Enum):
    """LED colors"""
    GREEN = "GREEN"
    YELLOW = "YELLOW"
    RED = "RED"
    BLUE = "BLUE"
    OFF = "OFF"


@dataclass
class AlertConfig:
    """Configuration for alert patterns"""
    led_color: LEDColor
    pattern: AlertPattern
    duration: int  # seconds
    buzzer_enabled: bool
    buzzer_frequency: int  # Hz
    display_message: str


class LocalAlerts:
    """
    Manages local alert indicators (LED, buzzer, display)
    """
    
    def __init__(self):
        self.led_state = LEDColor.OFF
        self.buzzer_active = False
        self.display_message = ""
        self.alert_active = False
        self.alert_thread = None
        
        # Alert configurations for different severity levels
        self.alert_configs = {
            "LOW": AlertConfig(
                led_color=LEDColor.BLUE,
                pattern=AlertPattern.SLOW_BLINK,
                duration=10,
                buzzer_enabled=False,
                buzzer_frequency=0,
                display_message="Low Priority Alert"
            ),
            "MEDIUM": AlertConfig(
                led_color=LEDColor.YELLOW,
                pattern=AlertPattern.FAST_BLINK,
                duration=30,
                buzzer_enabled=True,
                buzzer_frequency=1000,
                display_message="Medium Priority Alert"
            ),
            "HIGH": AlertConfig(
                led_color=LEDColor.RED,
                pattern=AlertPattern.FAST_BLINK,
                duration=60,
                buzzer_enabled=True,
                buzzer_frequency=2000,
                display_message="High Priority Alert"
            ),
            "CRITICAL": AlertConfig(
                led_color=LEDColor.RED,
                pattern=AlertPattern.SOS,
                duration=120,
                buzzer_enabled=True,
                buzzer_frequency=3000,
                display_message="CRITICAL ALERT"
            )
        }
    
    def trigger_alert(self, severity: str, message: str, custom_config: Optional[AlertConfig] = None):
        """Trigger a local alert with specified severity"""
        if self.alert_active:
            self.stop_alert()
        
        config = custom_config or self.alert_configs.get(severity)
        if not config:
            print(f"Unknown alert severity: {severity}")
            return
        
        self.alert_active = True
        self.display_message = f"{config.display_message}: {message}"
        
        # Start alert thread
        self.alert_thread = threading.Thread(
            target=self._run_alert_pattern,
            args=(config,),
            daemon=True
        )
        self.alert_thread.start()
        
        print(f"Local alert triggered: {severity} - {message}")
    
    def _run_alert_pattern(self, config: AlertConfig):
        """Run the alert pattern in a separate thread"""
        start_time = time.time()
        
        while self.alert_active and (time.time() - start_time) < config.duration:
            if config.pattern == AlertPattern.NORMAL:
                self._set_led(config.led_color)
                self._set_buzzer(False)
                time.sleep(1)
                
            elif config.pattern == AlertPattern.SLOW_BLINK:
                self._set_led(config.led_color)
                self._set_buzzer(config.buzzer_enabled)
                time.sleep(1)
                self._set_led(LEDColor.OFF)
                self._set_buzzer(False)
                time.sleep(1)
                
            elif config.pattern == AlertPattern.FAST_BLINK:
                for _ in range(3):
                    if not self.alert_active:
                        break
                    self._set_led(config.led_color)
                    self._set_buzzer(config.buzzer_enabled)
                    time.sleep(0.2)
                    self._set_led(LEDColor.OFF)
                    self._set_buzzer(False)
                    time.sleep(0.2)
                time.sleep(0.5)
                
            elif config.pattern == AlertPattern.CONTINUOUS:
                self._set_led(config.led_color)
                self._set_buzzer(config.buzzer_enabled)
                time.sleep(0.1)
                
            elif config.pattern == AlertPattern.SOS:
                # SOS pattern: ... --- ...
                self._sos_pattern(config)
        
        # Clean up
        self._set_led(LEDColor.OFF)
        self._set_buzzer(False)
        self.alert_active = False
    
    def _sos_pattern(self, config: AlertConfig):
        """SOS pattern: short-short-short-long-long-long-short-short-short"""
        sos_sequence = [0.2, 0.2, 0.2, 0.5, 0.5, 0.5, 0.2, 0.2, 0.2]
        
        for duration in sos_sequence:
            if not self.alert_active:
                break
            self._set_led(config.led_color)
            self._set_buzzer(config.buzzer_enabled)
            time.sleep(duration)
            self._set_led(LEDColor.OFF)
            self._set_buzzer(False)
            time.sleep(0.1)
        
        time.sleep(1)  # Pause between SOS sequences
    
    def _set_led(self, color: LEDColor):
        """Set LED color (simulated)"""
        self.led_state = color
        # In real implementation: control actual LED hardware
        print(f"LED: {color.value}")
    
    def _set_buzzer(self, active: bool):
        """Set buzzer state (simulated)"""
        self.buzzer_active = active
        # In real implementation: control actual buzzer hardware
        if active:
            print("BUZZER: ON")
        else:
            print("BUZZER: OFF")
    
    def stop_alert(self):
        """Stop current alert"""
        self.alert_active = False
        self._set_led(LEDColor.OFF)
        self._set_buzzer(False)
        self.display_message = ""
        
        if self.alert_thread and self.alert_thread.is_alive():
            self.alert_thread.join(timeout=1)
    
    def set_normal_status(self, message: str = "System Normal"):
        """Set normal status indication"""
        self.stop_alert()
        self.display_message = message
        self._set_led(LEDColor.GREEN)
        print(f"Status: {message}")
    
    def set_warning_status(self, message: str = "Warning"):
        """Set warning status indication"""
        self.stop_alert()
        self.display_message = message
        self._set_led(LEDColor.YELLOW)
        print(f"Warning: {message}")
    
    def get_status(self) -> Dict[str, Any]:
        """Get current alert status"""
        return {
            "alert_active": self.alert_active,
            "led_state": self.led_state.value,
            "buzzer_active": self.buzzer_active,
            "display_message": self.display_message
        }


class OLEDDisplay:
    """
    Simulated OLED display for status information
    """
    
    def __init__(self, width: int = 128, height: int = 64):
        self.width = width
        self.height = height
        self.current_text = ""
        self.display_on = True
        
    def clear(self):
        """Clear display"""
        self.current_text = ""
        print("OLED: Display cleared")
    
    def display_text(self, text: str, line: int = 0):
        """Display text on specified line"""
        self.current_text = text
        print(f"OLED Line {line}: {text}")
    
    def display_multiline(self, lines: List[str]):
        """Display multiple lines of text"""
        self.current_text = "\n".join(lines)
        print("OLED Display:")
        for i, line in enumerate(lines):
            print(f"  Line {i}: {line}")
    
    def display_alert(self, alert_type: str, message: str, severity: str):
        """Display alert information"""
        lines = [
            f"ALERT: {alert_type}",
            f"Severity: {severity}",
            f"Message: {message}",
            f"Time: {time.strftime('%H:%M:%S')}"
        ]
        self.display_multiline(lines)
    
    def display_sensor_data(self, sensor_data: Dict[str, Any]):
        """Display sensor data"""
        lines = [
            "Sensor Data:",
            f"Temp: {sensor_data.get('temperature', {}).get('temperature', 'N/A')}°C",
            f"HR: {sensor_data.get('potentiometer', {}).get('heart_rate', 'N/A')} bpm",
            f"Battery: {sensor_data.get('battery', {}).get('level_percent', 'N/A')}%"
        ]
        self.display_multiline(lines)
    
    def display_status(self, status: str):
        """Display system status"""
        self.display_text(f"Status: {status}")
    
    def turn_off(self):
        """Turn off display"""
        self.display_on = False
        print("OLED: Display turned off")
    
    def turn_on(self):
        """Turn on display"""
        self.display_on = True
        print("OLED: Display turned on")


class AlertManager:
    """
    Manages all local alert components
    """
    
    def __init__(self):
        self.local_alerts = LocalAlerts()
        self.oled_display = OLEDDisplay()
        self.alert_history = []
        
    def handle_alert(self, alert_data: Dict[str, Any]):
        """Handle an alert by triggering appropriate local indicators"""
        severity = alert_data.get("severity", "MEDIUM")
        alert_type = alert_data.get("alert_type", "UNKNOWN")
        message = alert_data.get("message", "Alert triggered")
        
        # Trigger local alert
        self.local_alerts.trigger_alert(severity, message)
        
        # Update OLED display
        self.oled_display.display_alert(alert_type, message, severity)
        
        # Log alert
        self.alert_history.append({
            "timestamp": time.time(),
            "severity": severity,
            "type": alert_type,
            "message": message
        })
        
        print(f"Alert handled: {severity} - {alert_type} - {message}")
    
    def update_sensor_display(self, sensor_data: Dict[str, Any]):
        """Update display with current sensor data"""
        self.oled_display.display_sensor_data(sensor_data)
    
    def set_normal_status(self):
        """Set normal operating status"""
        self.local_alerts.set_normal_status()
        self.oled_display.display_status("Normal Operation")
    
    def set_warning_status(self, message: str):
        """Set warning status"""
        self.local_alerts.set_warning_status(message)
        self.oled_display.display_status(f"Warning: {message}")
    
    def get_status(self) -> Dict[str, Any]:
        """Get current alert manager status"""
        return {
            "local_alerts": self.local_alerts.get_status(),
            "display_on": self.oled_display.display_on,
            "alert_count": len(self.alert_history)
        }


if __name__ == "__main__":
    # Test local alert system
    print("Local Alert System Test")
    print("======================")
    
    alert_manager = AlertManager()
    
    # Test different alert severities
    test_alerts = [
        {
            "severity": "LOW",
            "alert_type": "BATTERY_LOW",
            "message": "Battery level below 20%"
        },
        {
            "severity": "MEDIUM",
            "alert_type": "HEART_RATE_HIGH",
            "message": "Heart rate elevated"
        },
        {
            "severity": "HIGH",
            "alert_type": "TEMP_HIGH",
            "message": "High temperature detected"
        },
        {
            "severity": "CRITICAL",
            "alert_type": "EMERGENCY_BUTTON",
            "message": "Emergency button pressed!"
        }
    ]
    
    for i, alert in enumerate(test_alerts):
        print(f"\nTest {i+1}: {alert['severity']} alert")
        alert_manager.handle_alert(alert)
        
        # Let alert run for a few seconds
        time.sleep(3)
        
        # Stop alert
        alert_manager.local_alerts.stop_alert()
        time.sleep(1)
    
    # Test normal status
    print("\nSetting normal status...")
    alert_manager.set_normal_status()
    
    # Test sensor data display
    print("\nDisplaying sensor data...")
    test_sensor_data = {
        "temperature": {"temperature": 36.8},
        "potentiometer": {"heart_rate": 75},
        "battery": {"level_percent": 85.0}
    }
    alert_manager.update_sensor_display(test_sensor_data)
    
    # Show final status
    print(f"\nFinal status: {alert_manager.get_status()}")
