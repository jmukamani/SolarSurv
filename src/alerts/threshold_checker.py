"""
Solar-Powered Health Surveillance System - Threshold Detection Module
Monitors sensor readings against configurable thresholds and triggers alerts
"""

import time
from typing import Dict, List, Any, Optional
from dataclasses import dataclass
from enum import Enum


class AlertType(Enum):
    """Types of alerts that can be triggered"""
    TEMP_HIGH = "TEMP_HIGH"
    TEMP_LOW = "TEMP_LOW"
    EMERGENCY_BUTTON = "EMERGENCY_BUTTON"
    HEART_RATE_HIGH = "HEART_RATE_HIGH"
    HEART_RATE_LOW = "HEART_RATE_LOW"
    BP_HIGH = "BP_HIGH"
    BP_LOW = "BP_LOW"
    BATTERY_LOW = "BATTERY_LOW"
    BATTERY_CRITICAL = "BATTERY_CRITICAL"
    SENSOR_FAILURE = "SENSOR_FAILURE"


class AlertSeverity(Enum):
    """Alert severity levels"""
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"


@dataclass
class Alert:
    """Alert data structure"""
    alert_type: AlertType
    severity: AlertSeverity
    message: str
    value: float
    threshold: float
    timestamp: str
    device_id: str
    acknowledged: bool = False


@dataclass
class ThresholdConfig:
    """Configuration for sensor thresholds"""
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
    
    # Alert escalation settings
    escalation_delay: int = 300  # seconds
    max_alerts_per_hour: int = 10


class ThresholdChecker:
    """
    Monitors sensor readings against thresholds and generates alerts
    """
    
    def __init__(self, device_id: str = "SolarSurv001"):
        self.device_id = device_id
        self.config = ThresholdConfig()
        self.active_alerts: List[Alert] = []
        self.alert_history: List[Alert] = []
        self.last_alert_times: Dict[AlertType, float] = {}
        self.alert_counts: Dict[AlertType, int] = {}
        
    def update_config(self, new_config: ThresholdConfig):
        """Update threshold configuration"""
        self.config = new_config
        
    def check_temperature(self, temperature: float) -> List[Alert]:
        """Check temperature against thresholds"""
        alerts = []
        
        if temperature > self.config.temp_max:
            alert = Alert(
                alert_type=AlertType.TEMP_HIGH,
                severity=AlertSeverity.HIGH,
                message=f"High temperature detected: {temperature}°C",
                value=temperature,
                threshold=self.config.temp_max,
                timestamp=time.strftime("%Y%m%d_%H%M%S"),
                device_id=self.device_id
            )
            alerts.append(alert)
            
        elif temperature < self.config.temp_min:
            alert = Alert(
                alert_type=AlertType.TEMP_LOW,
                severity=AlertSeverity.HIGH,
                message=f"Low temperature detected: {temperature}°C",
                value=temperature,
                threshold=self.config.temp_min,
                timestamp=time.strftime("%Y%m%d_%H%M%S"),
                device_id=self.device_id
            )
            alerts.append(alert)
            
        return alerts
    
    def check_emergency_button(self, pressed: bool) -> List[Alert]:
        """Check emergency button state"""
        alerts = []
        
        if pressed:
            alert = Alert(
                alert_type=AlertType.EMERGENCY_BUTTON,
                severity=AlertSeverity.CRITICAL,
                message="Emergency button pressed!",
                value=1.0,
                threshold=0.0,
                timestamp=time.strftime("%Y%m%d_%H%M%S"),
                device_id=self.device_id
            )
            alerts.append(alert)
            
        return alerts
    
    def check_heart_rate(self, heart_rate: int) -> List[Alert]:
        """Check heart rate against thresholds"""
        alerts = []
        
        if heart_rate > self.config.heart_rate_max:
            alert = Alert(
                alert_type=AlertType.HEART_RATE_HIGH,
                severity=AlertSeverity.MEDIUM,
                message=f"High heart rate: {heart_rate} bpm",
                value=heart_rate,
                threshold=self.config.heart_rate_max,
                timestamp=time.strftime("%Y%m%d_%H%M%S"),
                device_id=self.device_id
            )
            alerts.append(alert)
            
        elif heart_rate < self.config.heart_rate_min:
            alert = Alert(
                alert_type=AlertType.HEART_RATE_LOW,
                severity=AlertSeverity.MEDIUM,
                message=f"Low heart rate: {heart_rate} bpm",
                value=heart_rate,
                threshold=self.config.heart_rate_min,
                timestamp=time.strftime("%Y%m%d_%H%M%S"),
                device_id=self.device_id
            )
            alerts.append(alert)
            
        return alerts
    
    def check_blood_pressure(self, systolic: int, diastolic: int) -> List[Alert]:
        """Check blood pressure against thresholds"""
        alerts = []
        
        if systolic > self.config.bp_systolic_max or diastolic > self.config.bp_diastolic_max:
            alert = Alert(
                alert_type=AlertType.BP_HIGH,
                severity=AlertSeverity.MEDIUM,
                message=f"High blood pressure: {systolic}/{diastolic} mmHg",
                value=systolic,
                threshold=self.config.bp_systolic_max,
                timestamp=time.strftime("%Y%m%d_%H%M%S"),
                device_id=self.device_id
            )
            alerts.append(alert)
            
        elif systolic < self.config.bp_systolic_min or diastolic < self.config.bp_diastolic_min:
            alert = Alert(
                alert_type=AlertType.BP_LOW,
                severity=AlertSeverity.MEDIUM,
                message=f"Low blood pressure: {systolic}/{diastolic} mmHg",
                value=systolic,
                threshold=self.config.bp_systolic_min,
                timestamp=time.strftime("%Y%m%d_%H%M%S"),
                device_id=self.device_id
            )
            alerts.append(alert)
            
        return alerts
    
    def check_battery_level(self, battery_level: float) -> List[Alert]:
        """Check battery level against thresholds"""
        alerts = []
        
        if battery_level <= self.config.battery_critical:
            alert = Alert(
                alert_type=AlertType.BATTERY_CRITICAL,
                severity=AlertSeverity.CRITICAL,
                message=f"Critical battery level: {battery_level}%",
                value=battery_level,
                threshold=self.config.battery_critical,
                timestamp=time.strftime("%Y%m%d_%H%M%S"),
                device_id=self.device_id
            )
            alerts.append(alert)
            
        elif battery_level <= self.config.battery_low:
            alert = Alert(
                alert_type=AlertType.BATTERY_LOW,
                severity=AlertSeverity.MEDIUM,
                message=f"Low battery level: {battery_level}%",
                value=battery_level,
                threshold=self.config.battery_low,
                timestamp=time.strftime("%Y%m%d_%H%M%S"),
                device_id=self.device_id
            )
            alerts.append(alert)
            
        return alerts
    
    def check_sensor_failure(self, sensor_readings: Dict[str, Any]) -> List[Alert]:
        """Check for sensor failures"""
        alerts = []
        
        for sensor_name, reading in sensor_readings.items():
            if "error" in reading:
                alert = Alert(
                    alert_type=AlertType.SENSOR_FAILURE,
                    severity=AlertSeverity.HIGH,
                    message=f"Sensor failure: {sensor_name} - {reading['error']}",
                    value=0.0,
                    threshold=1.0,
                    timestamp=time.strftime("%Y%m%d_%H%M%S"),
                    device_id=self.device_id
                )
                alerts.append(alert)
                
        return alerts
    
    def check_all_thresholds(self, sensor_readings: Dict[str, Any]) -> List[Alert]:
        """Check all sensor readings against thresholds"""
        all_alerts = []
        
        # Check temperature
        if "temperature" in sensor_readings and "temperature" in sensor_readings["temperature"]:
            temp_alerts = self.check_temperature(sensor_readings["temperature"]["temperature"])
            all_alerts.extend(temp_alerts)
        
        # Check emergency button
        if "emergency_button" in sensor_readings and "pressed" in sensor_readings["emergency_button"]:
            emergency_alerts = self.check_emergency_button(sensor_readings["emergency_button"]["pressed"])
            all_alerts.extend(emergency_alerts)
        
        # Check heart rate
        if "potentiometer" in sensor_readings and "heart_rate" in sensor_readings["potentiometer"]:
            hr_alerts = self.check_heart_rate(sensor_readings["potentiometer"]["heart_rate"])
            all_alerts.extend(hr_alerts)
        
        # Check blood pressure
        if "potentiometer" in sensor_readings:
            pot_data = sensor_readings["potentiometer"]
            if "bp_systolic" in pot_data and "bp_diastolic" in pot_data:
                bp_alerts = self.check_blood_pressure(pot_data["bp_systolic"], pot_data["bp_diastolic"])
                all_alerts.extend(bp_alerts)
        
        # Check battery level
        if "battery" in sensor_readings and "level_percent" in sensor_readings["battery"]:
            battery_alerts = self.check_battery_level(sensor_readings["battery"]["level_percent"])
            all_alerts.extend(battery_alerts)
        
        # Check for sensor failures
        failure_alerts = self.check_sensor_failure(sensor_readings)
        all_alerts.extend(failure_alerts)
        
        # Filter alerts based on rate limiting
        filtered_alerts = self._filter_rate_limited_alerts(all_alerts)
        
        # Add new alerts to active list
        for alert in filtered_alerts:
            self.active_alerts.append(alert)
            self.alert_history.append(alert)
            
        return filtered_alerts
    
    def _filter_rate_limited_alerts(self, alerts: List[Alert]) -> List[Alert]:
        """Filter alerts based on rate limiting rules"""
        current_time = time.time()
        filtered_alerts = []
        
        for alert in alerts:
            alert_type = alert.alert_type
            
            # Check if we've exceeded the rate limit for this alert type
            if alert_type in self.alert_counts:
                # Count alerts in the last hour
                hour_ago = current_time - 3600
                recent_count = sum(1 for a in self.alert_history 
                                 if a.alert_type == alert_type and 
                                 time.mktime(time.strptime(a.timestamp, "%Y%m%d_%H%M%S")) > hour_ago)
                
                if recent_count >= self.config.max_alerts_per_hour:
                    continue
            
            # Check escalation delay
            if alert_type in self.last_alert_times:
                time_since_last = current_time - self.last_alert_times[alert_type]
                if time_since_last < self.config.escalation_delay:
                    continue
            
            # Update tracking
            self.last_alert_times[alert_type] = current_time
            self.alert_counts[alert_type] = self.alert_counts.get(alert_type, 0) + 1
            
            filtered_alerts.append(alert)
        
        return filtered_alerts
    
    def acknowledge_alert(self, alert_index: int) -> bool:
        """Acknowledge an alert by index"""
        if 0 <= alert_index < len(self.active_alerts):
            self.active_alerts[alert_index].acknowledged = True
            return True
        return False
    
    def clear_acknowledged_alerts(self):
        """Remove acknowledged alerts from active list"""
        self.active_alerts = [alert for alert in self.active_alerts if not alert.acknowledged]
    
    def get_active_alerts(self) -> List[Alert]:
        """Get list of active (unacknowledged) alerts"""
        return [alert for alert in self.active_alerts if not alert.acknowledged]
    
    def get_alert_summary(self) -> Dict[str, Any]:
        """Get summary of alert status"""
        active_count = len(self.get_active_alerts())
        total_count = len(self.alert_history)
        
        severity_counts = {}
        for alert in self.active_alerts:
            severity = alert.severity.value
            severity_counts[severity] = severity_counts.get(severity, 0) + 1
        
        return {
            "active_alerts": active_count,
            "total_alerts": total_count,
            "severity_breakdown": severity_counts,
            "device_id": self.device_id,
            "last_check": time.strftime("%Y%m%d_%H%M%S")
        }


if __name__ == "__main__":
    # Test threshold checker
    print("Threshold Checker Test")
    print("=====================")
    
    checker = ThresholdChecker("TestDevice001")
    
    # Test with various sensor readings
    test_readings = [
        {
            "temperature": {"temperature": 39.2},
            "emergency_button": {"pressed": False},
            "potentiometer": {"heart_rate": 85, "bp_systolic": 130, "bp_diastolic": 85},
            "battery": {"level_percent": 75.0}
        },
        {
            "temperature": {"temperature": 35.5},
            "emergency_button": {"pressed": True},
            "potentiometer": {"heart_rate": 45, "bp_systolic": 90, "bp_diastolic": 60},
            "battery": {"level_percent": 15.0}
        },
        {
            "temperature": {"temperature": 36.8},
            "emergency_button": {"pressed": False},
            "potentiometer": {"heart_rate": 110, "bp_systolic": 150, "bp_diastolic": 95},
            "battery": {"level_percent": 5.0}
        }
    ]
    
    for i, readings in enumerate(test_readings):
        print(f"\nTest {i+1}:")
        alerts = checker.check_all_thresholds(readings)
        
        if alerts:
            for alert in alerts:
                print(f"  ALERT: {alert.severity.value} - {alert.message}")
        else:
            print("  No alerts triggered")
        
        # Show summary
        summary = checker.get_alert_summary()
        print(f"  Active alerts: {summary['active_alerts']}")
        print(f"  Severity breakdown: {summary['severity_breakdown']}")
