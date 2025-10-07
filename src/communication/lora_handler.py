"""
Solar-Powered Health Surveillance System - LoRa Communication Module
Handles LoRa radio communication for local mesh networking
"""

import time
import json
import random
from typing import Dict, List, Any, Optional, Set
from dataclasses import dataclass
from enum import Enum


class LoRaStatus(Enum):
    """LoRa module status"""
    IDLE = "IDLE"
    TRANSMITTING = "TRANSMITTING"
    RECEIVING = "RECEIVING"
    SLEEP = "SLEEP"
    ERROR = "ERROR"


class MessageType(Enum):
    """Types of LoRa messages"""
    ALERT = "ALERT"
    STATUS = "STATUS"
    DATA = "DATA"
    ACK = "ACK"
    HEARTBEAT = "HEARTBEAT"
    ROUTE_REQUEST = "ROUTE_REQUEST"
    ROUTE_REPLY = "ROUTE_REPLY"


@dataclass
class LoRaMessage:
    """LoRa message data structure"""
    sender_id: str
    receiver_id: str
    message_type: MessageType
    payload: Dict[str, Any]
    timestamp: str
    sequence_number: int
    hop_count: int = 0
    max_hops: int = 3


@dataclass
class LoRaConfig:
    """LoRa configuration parameters"""
    frequency: float = 915.0  # MHz
    spreading_factor: int = 7
    bandwidth: int = 125  # kHz
    coding_rate: int = 5
    tx_power: int = 14  # dBm
    preamble_length: int = 8
    sync_word: int = 0x12
    crc_enabled: bool = True
    implicit_header: bool = False


class LoRaHandler:
    """
    Handles LoRa radio communication
    """
    
    def __init__(self, device_id: str = "SolarSurv001"):
        self.device_id = device_id
        self.config = LoRaConfig()
        self.status = LoRaStatus.IDLE
        self.initialized = False
        
        # Message handling
        self.message_queue: List[LoRaMessage] = []
        self.received_messages: List[LoRaMessage] = []
        self.sequence_number = 0
        self.ack_timeout = 5.0  # seconds
        
        # Network topology
        self.neighbors: Set[str] = set()
        self.routing_table: Dict[str, str] = {}  # destination -> next_hop
        self.last_heartbeat: Dict[str, float] = {}
        
        # Statistics
        self.tx_count = 0
        self.rx_count = 0
        self.tx_errors = 0
        self.rx_errors = 0
        
        # Simulation parameters
        self.range_meters = 1000  # Communication range
        self.packet_loss_rate = 0.05  # 5% packet loss
        
    def initialize(self) -> bool:
        """Initialize LoRa module"""
        try:
            # In real implementation:
            # - Initialize SPI communication
            # - Configure LoRa parameters
            # - Set up interrupt handlers
            # - Perform self-test
            
            print(f"Initializing LoRa module for device {self.device_id}")
            time.sleep(0.5)  # Simulate initialization time
            
            self.status = LoRaStatus.IDLE
            self.initialized = True
            
            # Start listening for messages
            self._start_receive_mode()
            
            print("LoRa module initialized successfully")
            return True
            
        except Exception as e:
            print(f"LoRa initialization failed: {e}")
            self.status = LoRaStatus.ERROR
            return False
    
    def _start_receive_mode(self) -> None:
        """Start listening for incoming messages"""
        if self.initialized:
            self.status = LoRaStatus.RECEIVING
            print("LoRa in receive mode")
    
    def _start_transmit_mode(self) -> None:
        """Start transmit mode"""
        if self.initialized:
            self.status = LoRaStatus.TRANSMITTING
            print("LoRa in transmit mode")
    
    def send_message(self, receiver_id: str, message_type: MessageType, payload: Dict[str, Any]) -> bool:
        """Send a LoRa message"""
        if not self.initialized:
            return False
        
        # Create message
        message = LoRaMessage(
            sender_id=self.device_id,
            receiver_id=receiver_id,
            message_type=message_type,
            payload=payload,
            timestamp=time.strftime("%Y%m%d_%H%M%S"),
            sequence_number=self.sequence_number,
            hop_count=0
        )
        
        self.sequence_number += 1
        
        # Simulate transmission
        return self._transmit_message(message)
    
    def _transmit_message(self, message: LoRaMessage) -> bool:
        """Transmit a message via LoRa"""
        try:
            self._start_transmit_mode()
            
            # Simulate transmission time
            transmission_time = 0.1 + len(json.dumps(message.payload)) * 0.001
            time.sleep(transmission_time)
            
            # Simulate packet loss
            if random.random() < self.packet_loss_rate:
                print(f"Packet lost during transmission to {message.receiver_id}")
                self.tx_errors += 1
                self._start_receive_mode()
                return False
            
            # In real implementation:
            # - Convert message to bytes
            # - Send via LoRa radio
            # - Wait for transmission complete
            
            print(f"Message sent to {message.receiver_id}: {message.message_type.value}")
            self.tx_count += 1
            
            # Add to message queue for acknowledgment tracking
            self.message_queue.append(message)
            
            self._start_receive_mode()
            return True
            
        except Exception as e:
            print(f"Transmission failed: {e}")
            self.tx_errors += 1
            self._start_receive_mode()
            return False
    
    def receive_message(self) -> Optional[LoRaMessage]:
        """Receive a LoRa message"""
        if not self.initialized or self.status != LoRaStatus.RECEIVING:
            return None
        
        # Simulate message reception
        if random.random() < 0.1:  # 10% chance of receiving a message
            # Simulate receiving a message from a neighbor
            sender_id = f"Device{random.randint(100, 999)}"
            message_type = random.choice(list(MessageType))
            
            payload = {
                "data": f"Test message from {sender_id}",
                "timestamp": time.strftime("%Y%m%d_%H%M%S")
            }
            
            message = LoRaMessage(
                sender_id=sender_id,
                receiver_id=self.device_id,
                message_type=message_type,
                payload=payload,
                timestamp=time.strftime("%Y%m%d_%H%M%S"),
                sequence_number=random.randint(1, 1000),
                hop_count=0
            )
            
            # Simulate packet loss
            if random.random() < self.packet_loss_rate:
                return None
            
            self.received_messages.append(message)
            self.rx_count += 1
            
            # Update neighbor information
            self.neighbors.add(sender_id)
            self.last_heartbeat[sender_id] = time.time()
            
            print(f"Message received from {sender_id}: {message_type.value}")
            return message
        
        return None
    
    def send_alert(self, alert_data: Dict[str, Any], target_devices: Optional[List[str]] = None) -> List[bool]:
        """Send alert message to target devices"""
        if not target_devices:
            target_devices = list(self.neighbors)
        
        results = []
        for device_id in target_devices:
            success = self.send_message(device_id, MessageType.ALERT, alert_data)
            results.append(success)
        
        return results
    
    def send_heartbeat(self) -> None:
        """Send heartbeat to maintain network connectivity"""
        heartbeat_data = {
            "device_id": self.device_id,
            "battery_level": random.uniform(20, 100),  # Simulated
            "status": "ONLINE",
            "timestamp": time.strftime("%Y%m%d_%H%M%S")
        }
        
        # Send to all neighbors
        for neighbor in self.neighbors:
            self.send_message(neighbor, MessageType.HEARTBEAT, heartbeat_data)
    
    def send_status_update(self, status_data: Dict[str, Any]) -> None:
        """Send status update to network"""
        for neighbor in self.neighbors:
            self.send_message(neighbor, MessageType.STATUS, status_data)
    
    def discover_neighbors(self) -> Set[str]:
        """Discover nearby LoRa devices"""
        # Send route request to discover neighbors
        discovery_data = {
            "device_id": self.device_id,
            "timestamp": time.strftime("%Y%m%d_%H%M%S")
        }
        
        # Broadcast route request
        self.send_message("BROADCAST", MessageType.ROUTE_REQUEST, discovery_data)
        
        # Wait for responses
        time.sleep(2)
        
        # Process received route replies
        discovered_neighbors = set()
        for message in self.received_messages:
            if message.message_type == MessageType.ROUTE_REPLY:
                discovered_neighbors.add(message.sender_id)
        
        self.neighbors.update(discovered_neighbors)
        return discovered_neighbors
    
    def process_received_messages(self) -> List[LoRaMessage]:
        """Process all received messages"""
        processed_messages = []
        
        for message in self.received_messages:
            if message.message_type == MessageType.ALERT:
                self._handle_alert_message(message)
            elif message.message_type == MessageType.HEARTBEAT:
                self._handle_heartbeat_message(message)
            elif message.message_type == MessageType.STATUS:
                self._handle_status_message(message)
            elif message.message_type == MessageType.ROUTE_REQUEST:
                self._handle_route_request(message)
            elif message.message_type == MessageType.ROUTE_REPLY:
                self._handle_route_reply(message)
            
            processed_messages.append(message)
        
        # Clear processed messages
        self.received_messages.clear()
        
        return processed_messages
    
    def _handle_alert_message(self, message: LoRaMessage) -> None:
        """Handle received alert message"""
        print(f"Alert received from {message.sender_id}: {message.payload}")
        
        # Forward alert if hop count allows
        if message.hop_count < message.max_hops:
            self._forward_alert(message)
    
    def _handle_heartbeat_message(self, message: LoRaMessage) -> None:
        """Handle received heartbeat message"""
        sender_id = message.payload.get("device_id", message.sender_id)
        self.neighbors.add(sender_id)
        self.last_heartbeat[sender_id] = time.time()
    
    def _handle_status_message(self, message: LoRaMessage) -> None:
        """Handle received status message"""
        print(f"Status update from {message.sender_id}: {message.payload}")
    
    def _handle_route_request(self, message: LoRaMessage) -> None:
        """Handle route request message"""
        # Reply with route information
        route_data = {
            "device_id": self.device_id,
            "neighbors": list(self.neighbors),
            "timestamp": time.strftime("%Y%m%d_%H%M%S")
        }
        
        self.send_message(message.sender_id, MessageType.ROUTE_REPLY, route_data)
    
    def _handle_route_reply(self, message: LoRaMessage) -> None:
        """Handle route reply message"""
        neighbors = message.payload.get("neighbors", [])
        for neighbor in neighbors:
            if neighbor != self.device_id:
                self.neighbors.add(neighbor)
    
    def _forward_alert(self, message: LoRaMessage) -> None:
        """Forward alert message to other neighbors"""
        message.hop_count += 1
        
        for neighbor in self.neighbors:
            if neighbor != message.sender_id:
                self.send_message(neighbor, MessageType.ALERT, message.payload)
    
    def get_network_status(self) -> Dict[str, Any]:
        """Get network status information"""
        return {
            "device_id": self.device_id,
            "status": self.status.value,
            "neighbors": list(self.neighbors),
            "neighbor_count": len(self.neighbors),
            "tx_count": self.tx_count,
            "rx_count": self.rx_count,
            "tx_errors": self.tx_errors,
            "rx_errors": self.rx_errors,
            "packet_loss_rate": self.packet_loss_rate,
            "range_meters": self.range_meters,
            "last_heartbeat": self.last_heartbeat
        }
    
    def cleanup_old_neighbors(self, timeout: float = 300.0) -> None:
        """Remove neighbors that haven't been heard from"""
        current_time = time.time()
        old_neighbors = []
        
        for neighbor, last_seen in self.last_heartbeat.items():
            if current_time - last_seen > timeout:
                old_neighbors.append(neighbor)
        
        for neighbor in old_neighbors:
            self.neighbors.discard(neighbor)
            del self.last_heartbeat[neighbor]
            print(f"Removed stale neighbor: {neighbor}")


class LoRaManager:
    """
    Manages LoRa communication for the health surveillance system
    """
    
    def __init__(self, device_id: str = "SolarSurv001"):
        self.lora_handler = LoRaHandler(device_id)
        self.alert_forwarding_enabled = True
        self.heartbeat_interval = 60  # seconds
        self.last_heartbeat_time = 0
        
    def initialize(self) -> bool:
        """Initialize LoRa manager"""
        return self.lora_handler.initialize()
    
    def send_alert(self, alert_data: Dict[str, Any]) -> bool:
        """Send alert via LoRa"""
        # Format alert message
        lora_alert = {
            "alert_type": alert_data.get("alert_type", "UNKNOWN"),
            "severity": alert_data.get("severity", "MEDIUM"),
            "message": alert_data.get("message", "Alert triggered"),
            "device_id": alert_data.get("device_id", self.lora_handler.device_id),
            "timestamp": alert_data.get("timestamp", time.strftime("%Y%m%d_%H%M%S")),
            "battery_level": alert_data.get("battery_level", "N/A")
        }
        
        # Send to all neighbors
        results = self.lora_handler.send_alert(lora_alert)
        
        success_count = sum(results)
        total_count = len(results)
        
        print(f"LoRa alert sent to {success_count}/{total_count} neighbors")
        return success_count > 0
    
    def process_messages(self) -> List[Dict[str, Any]]:
        """Process received LoRa messages"""
        # Receive new messages
        while True:
            message = self.lora_handler.receive_message()
            if message is None:
                break
        
        # Process all received messages
        processed_messages = self.lora_handler.process_received_messages()
        
        # Convert to alert format for system integration
        alerts = []
        for message in processed_messages:
            if message.message_type == MessageType.ALERT:
                alerts.append({
                    "source": "LoRa",
                    "sender_id": message.sender_id,
                    "alert_data": message.payload,
                    "timestamp": message.timestamp
                })
        
        return alerts
    
    def maintain_network(self) -> None:
        """Maintain network connectivity"""
        current_time = time.time()
        
        # Send heartbeat if needed
        if current_time - self.last_heartbeat_time >= self.heartbeat_interval:
            self.lora_handler.send_heartbeat()
            self.last_heartbeat_time = current_time
        
        # Clean up old neighbors
        self.lora_handler.cleanup_old_neighbors()
        
        # Discover new neighbors periodically
        if random.random() < 0.1:  # 10% chance
            self.lora_handler.discover_neighbors()
    
    def get_status(self) -> Dict[str, Any]:
        """Get LoRa manager status"""
        return {
            "lora_status": self.lora_handler.get_network_status(),
            "alert_forwarding": self.alert_forwarding_enabled,
            "heartbeat_interval": self.heartbeat_interval
        }


if __name__ == "__main__":
    # Test LoRa handler
    print("LoRa Communication Test")
    print("=======================")
    
    lora_manager = LoRaManager("TestDevice001")
    
    # Initialize LoRa
    if lora_manager.initialize():
        print("LoRa manager initialized successfully")
        
        # Discover neighbors
        print("\nDiscovering neighbors...")
        neighbors = lora_manager.lora_handler.discover_neighbors()
        print(f"Discovered {len(neighbors)} neighbors: {neighbors}")
        
        # Send test alert
        print("\nSending test alert...")
        test_alert = {
            "alert_type": "TEMP_HIGH",
            "severity": "HIGH",
            "message": "High temperature detected",
            "device_id": "TestDevice001",
            "timestamp": time.strftime("%Y%m%d_%H%M%S"),
            "battery_level": 85
        }
        
        success = lora_manager.send_alert(test_alert)
        print(f"Alert sent: {'Success' if success else 'Failed'}")
        
        # Process messages
        print("\nProcessing messages...")
        alerts = lora_manager.process_messages()
        print(f"Processed {len(alerts)} alerts")
        
        # Maintain network
        print("\nMaintaining network...")
        lora_manager.maintain_network()
        
        # Show status
        status = lora_manager.get_status()
        print(f"\nLoRa Manager Status:")
        print(f"  Device ID: {status['lora_status']['device_id']}")
        print(f"  Status: {status['lora_status']['status']}")
        print(f"  Neighbors: {status['lora_status']['neighbor_count']}")
        print(f"  TX Count: {status['lora_status']['tx_count']}")
        print(f"  RX Count: {status['lora_status']['rx_count']}")
        print(f"  TX Errors: {status['lora_status']['tx_errors']}")
        print(f"  RX Errors: {status['lora_status']['rx_errors']}")
        
    else:
        print("Failed to initialize LoRa manager")
