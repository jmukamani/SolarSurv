"""
Solar-Powered Health Surveillance System - SMS Handler Module
Handles SMS alerts via GSM module (SIM800L) for remote communication
"""

import time
import json
import random
from typing import Dict, List, Any, Optional
from dataclasses import dataclass
from enum import Enum


class SMSStatus(Enum):
    """SMS transmission status"""
    PENDING = "PENDING"
    SENT = "SENT"
    FAILED = "FAILED"
    RETRYING = "RETRYING"


@dataclass
class SMSMessage:
    """SMS message data structure"""
    recipient: str
    message: str
    timestamp: str
    status: SMSStatus
    retry_count: int = 0
    max_retries: int = 3


class GSMHandler:
    """
    Handles GSM module communication for SMS alerts
    """
    
    def __init__(self, device_id: str = "SolarSurv001"):
        self.device_id = device_id
        self.initialized = False
        self.signal_strength = 0
        self.network_registered = False
        self.sms_queue: List[SMSMessage] = []
        self.sent_messages: List[SMSMessage] = []
        self.failed_messages: List[SMSMessage] = []
        
        # Configuration
        self.default_recipients = []
        self.max_message_length = 160
        self.retry_delay = 30  # seconds
        
    def initialize(self) -> bool:
        """Initialize GSM module"""
        try:
            # In real implementation:
            # - Initialize UART communication
            # - Send AT commands to check module
            # - Configure SMS settings
            # - Check network registration
            
            print("Initializing GSM module...")
            time.sleep(1)  # Simulate initialization time
            
            # Simulate network registration
            self.network_registered = True
            self.signal_strength = random.randint(15, 31)  # dBm
            
            self.initialized = True
            print(f"GSM module initialized. Signal: {self.signal_strength} dBm")
            return True
            
        except Exception as e:
            print(f"GSM initialization failed: {e}")
            return False
    
    def check_signal_strength(self) -> int:
        """Check GSM signal strength"""
        if not self.initialized:
            return 0
        
        # In real implementation: send AT+CSQ command
        # Simulate signal strength variation
        import random
        self.signal_strength = random.randint(10, 31)
        return self.signal_strength
    
    def is_network_available(self) -> bool:
        """Check if network is available for SMS"""
        if not self.initialized:
            return False
        
        # Check signal strength (minimum 10 dBm for reliable communication)
        signal = self.check_signal_strength()
        return signal >= 10 and self.network_registered
    
    def format_alert_message(self, alert_data: Dict[str, Any]) -> str:
        """Format alert data into SMS message"""
        device_id = alert_data.get("device_id", self.device_id)
        alert_type = alert_data.get("alert_type", "UNKNOWN")
        severity = alert_data.get("severity", "MEDIUM")
        message = alert_data.get("message", "Alert triggered")
        timestamp = alert_data.get("timestamp", time.strftime("%Y%m%d_%H%M%S"))
        battery_level = alert_data.get("battery_level", "N/A")
        
        # Format message according to protocol specification
        sms_text = f"ID:{device_id}|TYPE:{alert_type}|VAL:{message}|TIME:{timestamp}|BAT:{battery_level}"
        
        # Truncate if too long
        if len(sms_text) > self.max_message_length:
            sms_text = sms_text[:self.max_message_length-3] + "..."
        
        return sms_text
    
    def send_sms(self, recipient: str, message: str) -> bool:
        """Send SMS to recipient"""
        if not self.is_network_available():
            print(f"Cannot send SMS - no network available")
            return False
        
        try:
            # In real implementation:
            # - Send AT+CMGS command
            # - Wait for prompt
            # - Send message
            # - Wait for confirmation
            
            print(f"Sending SMS to {recipient}: {message}")
            time.sleep(0.5)  # Simulate transmission time
            
            # Simulate occasional failures
            import random
            if random.random() < 0.1:  # 10% failure rate
                print("SMS transmission failed")
                return False
            
            print("SMS sent successfully")
            return True
            
        except Exception as e:
            print(f"SMS send failed: {e}")
            return False
    
    def queue_sms(self, recipient: str, message: str) -> SMSMessage:
        """Queue SMS for transmission"""
        sms = SMSMessage(
            recipient=recipient,
            message=message,
            timestamp=time.strftime("%Y%m%d_%H%M%S"),
            status=SMSStatus.PENDING
        )
        
        self.sms_queue.append(sms)
        print(f"SMS queued for {recipient}")
        return sms
    
    def process_sms_queue(self):
        """Process queued SMS messages"""
        if not self.sms_queue:
            return
        
        messages_to_remove = []
        
        for sms in self.sms_queue:
            if sms.status == SMSStatus.PENDING:
                sms.status = SMSStatus.RETRYING
                sms.retry_count += 1
                
                success = self.send_sms(sms.recipient, sms.message)
                
                if success:
                    sms.status = SMSStatus.SENT
                    self.sent_messages.append(sms)
                    messages_to_remove.append(sms)
                else:
                    if sms.retry_count >= sms.max_retries:
                        sms.status = SMSStatus.FAILED
                        self.failed_messages.append(sms)
                        messages_to_remove.append(sms)
                    else:
                        sms.status = SMSStatus.PENDING
                        print(f"SMS failed, will retry ({sms.retry_count}/{sms.max_retries})")
        
        # Remove processed messages
        for sms in messages_to_remove:
            self.sms_queue.remove(sms)
    
    def send_alert_sms(self, alert_data: Dict[str, Any], recipients: Optional[List[str]] = None) -> List[SMSMessage]:
        """Send alert via SMS to specified recipients"""
        if not recipients:
            recipients = self.default_recipients
        
        if not recipients:
            print("No SMS recipients configured")
            return []
        
        message = self.format_alert_message(alert_data)
        sent_sms = []
        
        for recipient in recipients:
            sms = self.queue_sms(recipient, message)
            sent_sms.append(sms)
        
        return sent_sms
    
    def add_recipient(self, phone_number: str):
        """Add SMS recipient"""
        if phone_number not in self.default_recipients:
            self.default_recipients.append(phone_number)
            print(f"Added SMS recipient: {phone_number}")
    
    def remove_recipient(self, phone_number: str):
        """Remove SMS recipient"""
        if phone_number in self.default_recipients:
            self.default_recipients.remove(phone_number)
            print(f"Removed SMS recipient: {phone_number}")
    
    def get_status(self) -> Dict[str, Any]:
        """Get GSM handler status"""
        return {
            "initialized": self.initialized,
            "network_registered": self.network_registered,
            "signal_strength": self.signal_strength,
            "queued_messages": len(self.sms_queue),
            "sent_messages": len(self.sent_messages),
            "failed_messages": len(self.failed_messages),
            "recipients": self.default_recipients
        }
    
    def get_queue_status(self) -> List[Dict[str, Any]]:
        """Get detailed queue status"""
        queue_status = []
        for sms in self.sms_queue:
            queue_status.append({
                "recipient": sms.recipient,
                "status": sms.status.value,
                "retry_count": sms.retry_count,
                "timestamp": sms.timestamp
            })
        return queue_status


class SMSManager:
    """
    Manages SMS communication for the health surveillance system
    """
    
    def __init__(self, device_id: str = "SolarSurv001"):
        self.gsm_handler = GSMHandler(device_id)
        self.alert_recipients = {}
        self.last_processed_time = time.time()
        
    def initialize(self) -> bool:
        """Initialize SMS manager"""
        return self.gsm_handler.initialize()
    
    def configure_alert_recipients(self, alert_types: Dict[str, List[str]]):
        """Configure recipients for different alert types"""
        self.alert_recipients = alert_types
        print(f"Configured alert recipients: {alert_types}")
    
    def send_alert(self, alert_data: Dict[str, Any]) -> bool:
        """Send alert via SMS"""
        alert_type = alert_data.get("alert_type", "UNKNOWN")
        
        # Get recipients for this alert type
        recipients = self.alert_recipients.get(alert_type, [])
        if not recipients:
            recipients = self.alert_recipients.get("DEFAULT", [])
        
        if not recipients:
            print(f"No recipients configured for alert type: {alert_type}")
            return False
        
        # Send SMS alerts
        sent_sms = self.gsm_handler.send_alert_sms(alert_data, recipients)
        
        if sent_sms:
            print(f"Alert SMS queued for {len(sent_sms)} recipients")
            return True
        else:
            print("Failed to queue alert SMS")
            return False
    
    def process_queue(self):
        """Process SMS queue"""
        self.gsm_handler.process_sms_queue()
    
    def get_status(self) -> Dict[str, Any]:
        """Get SMS manager status"""
        return {
            "gsm_status": self.gsm_handler.get_status(),
            "queue_status": self.gsm_handler.get_queue_status(),
            "alert_recipients": self.alert_recipients
        }


if __name__ == "__main__":
    # Test SMS handler
    print("SMS Handler Test")
    print("================")
    
    sms_manager = SMSManager("TestDevice001")
    
    # Initialize GSM module
    if sms_manager.initialize():
        print("SMS manager initialized successfully")
        
        # Configure recipients
        sms_manager.configure_alert_recipients({
            "TEMP_HIGH": ["+1234567890", "+0987654321"],
            "EMERGENCY_BUTTON": ["+1234567890"],
            "DEFAULT": ["+1234567890"]
        })
        
        # Test alert sending
        test_alerts = [
            {
                "device_id": "TestDevice001",
                "alert_type": "TEMP_HIGH",
                "severity": "HIGH",
                "message": "Temperature 39.2°C",
                "timestamp": "20231015_143022",
                "battery_level": 85
            },
            {
                "device_id": "TestDevice001",
                "alert_type": "EMERGENCY_BUTTON",
                "severity": "CRITICAL",
                "message": "Emergency button pressed!",
                "timestamp": "20231015_143025",
                "battery_level": 85
            }
        ]
        
        for alert in test_alerts:
            print(f"\nSending alert: {alert['alert_type']}")
            success = sms_manager.send_alert(alert)
            print(f"Alert queued: {success}")
        
        # Process queue
        print("\nProcessing SMS queue...")
        sms_manager.process_queue()
        
        # Show status
        status = sms_manager.get_status()
        print(f"\nSMS Manager Status:")
        print(f"  Network available: {status['gsm_status']['network_registered']}")
        print(f"  Signal strength: {status['gsm_status']['signal_strength']} dBm")
        print(f"  Queued messages: {status['gsm_status']['queued_messages']}")
        print(f"  Sent messages: {status['gsm_status']['sent_messages']}")
        print(f"  Failed messages: {status['gsm_status']['failed_messages']}")
        
    else:
        print("Failed to initialize SMS manager")
