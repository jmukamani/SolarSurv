"""
Solar-Powered Health Surveillance System - Data Storage Module
Handles SD card data logging with circular buffer and data compression
"""

import time
import json
import os
import gzip
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, asdict
from datetime import datetime
import threading


@dataclass
class LogEntry:
    """Data structure for log entries"""
    timestamp: str
    device_id: str
    entry_type: str  # "sensor_data", "alert", "system_event"
    data: Dict[str, Any]


class CircularBuffer:
    """
    Circular buffer for storing recent data in memory
    """
    
    def __init__(self, max_size: int = 100):
        self.max_size = max_size
        self.buffer = []
        self.head = 0
        self.tail = 0
        self.count = 0
        
    def add(self, item: Any) -> None:
        """Add item to circular buffer"""
        if self.count < self.max_size:
            self.buffer.append(item)
            self.count += 1
        else:
            self.buffer[self.tail] = item
            self.tail = (self.tail + 1) % self.max_size
            self.head = (self.head + 1) % self.max_size
    
    def get_all(self) -> List[Any]:
        """Get all items in chronological order"""
        if self.count == 0:
            return []
        
        if self.count < self.max_size:
            return self.buffer.copy()
        
        # Reconstruct chronological order
        result = []
        for i in range(self.count):
            index = (self.tail + i) % self.max_size
            result.append(self.buffer[index])
        
        return result
    
    def get_recent(self, count: int) -> List[Any]:
        """Get most recent items"""
        all_items = self.get_all()
        return all_items[-count:] if count <= len(all_items) else all_items
    
    def clear(self) -> None:
        """Clear buffer"""
        self.buffer.clear()
        self.head = 0
        self.tail = 0
        self.count = 0
    
    def size(self) -> int:
        """Get current buffer size"""
        return self.count


class SDCardLogger:
    """
    Handles SD card data logging with compression and rotation
    """
    
    def __init__(self, log_directory: str = "logs", max_file_size: int = 1024*1024):  # 1MB
        self.log_directory = log_directory
        self.max_file_size = max_file_size
        self.current_file = None
        self.file_lock = threading.Lock()
        self.compression_enabled = True
        
        # Create log directory if it doesn't exist
        os.makedirs(log_directory, exist_ok=True)
        
        # Initialize current log file
        self._open_new_log_file()
    
    def _open_new_log_file(self) -> None:
        """Open a new log file"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"health_surveillance_{timestamp}.log"
        
        if self.compression_enabled:
            filename += ".gz"
            self.current_file = gzip.open(os.path.join(self.log_directory, filename), 'wt')
        else:
            self.current_file = open(os.path.join(self.log_directory, filename), 'w')
        
        print(f"Opened new log file: {filename}")
    
    def _check_file_size(self) -> None:
        """Check if current file needs rotation"""
        if self.current_file and self.current_file.tell() >= self.max_file_size:
            self._rotate_log_file()
    
    def _rotate_log_file(self) -> None:
        """Rotate to a new log file"""
        if self.current_file:
            self.current_file.close()
        self._open_new_log_file()
    
    def log_entry(self, entry: LogEntry) -> bool:
        """Log an entry to SD card"""
        try:
            with self.file_lock:
                self._check_file_size()
                
                # Convert to JSON and write
                log_line = json.dumps(asdict(entry)) + "\n"
                self.current_file.write(log_line)
                self.current_file.flush()
                
                return True
                
        except Exception as e:
            print(f"Failed to log entry: {e}")
            return False
    
    def log_sensor_data(self, sensor_data: Dict[str, Any], device_id: str) -> bool:
        """Log sensor data"""
        entry = LogEntry(
            timestamp=datetime.now().strftime("%Y%m%d_%H%M%S"),
            device_id=device_id,
            entry_type="sensor_data",
            data=sensor_data
        )
        return self.log_entry(entry)
    
    def log_alert(self, alert_data: Dict[str, Any], device_id: str) -> bool:
        """Log alert data"""
        entry = LogEntry(
            timestamp=datetime.now().strftime("%Y%m%d_%H%M%S"),
            device_id=device_id,
            entry_type="alert",
            data=alert_data
        )
        return self.log_entry(entry)
    
    def log_system_event(self, event_data: Dict[str, Any], device_id: str) -> bool:
        """Log system event"""
        entry = LogEntry(
            timestamp=datetime.now().strftime("%Y%m%d_%H%M%S"),
            device_id=device_id,
            entry_type="system_event",
            data=event_data
        )
        return self.log_entry(entry)
    
    def read_log_file(self, filename: str) -> List[LogEntry]:
        """Read entries from a log file"""
        filepath = os.path.join(self.log_directory, filename)
        entries = []
        
        try:
            if filename.endswith('.gz'):
                with gzip.open(filepath, 'rt') as f:
                    for line in f:
                        entry_data = json.loads(line.strip())
                        entries.append(LogEntry(**entry_data))
            else:
                with open(filepath, 'r') as f:
                    for line in f:
                        entry_data = json.loads(line.strip())
                        entries.append(LogEntry(**entry_data))
        except Exception as e:
            print(f"Failed to read log file {filename}: {e}")
        
        return entries
    
    def get_log_files(self) -> List[str]:
        """Get list of available log files"""
        try:
            files = os.listdir(self.log_directory)
            log_files = [f for f in files if f.startswith('health_surveillance_')]
            return sorted(log_files)
        except Exception as e:
            print(f"Failed to list log files: {e}")
            return []
    
    def compress_old_logs(self) -> None:
        """Compress old uncompressed log files"""
        try:
            files = os.listdir(self.log_directory)
            for filename in files:
                if filename.startswith('health_surveillance_') and not filename.endswith('.gz'):
                    filepath = os.path.join(self.log_directory, filename)
                    compressed_path = filepath + '.gz'
                    
                    # Compress file
                    with open(filepath, 'rb') as f_in:
                        with gzip.open(compressed_path, 'wb') as f_out:
                            f_out.writelines(f_in)
                    
                    # Remove original file
                    os.remove(filepath)
                    print(f"Compressed log file: {filename}")
                    
        except Exception as e:
            print(f"Failed to compress old logs: {e}")
    
    def cleanup_old_logs(self, max_files: int = 10) -> None:
        """Remove old log files, keeping only the most recent ones"""
        try:
            log_files = self.get_log_files()
            if len(log_files) > max_files:
                files_to_remove = log_files[:-max_files]
                for filename in files_to_remove:
                    filepath = os.path.join(self.log_directory, filename)
                    os.remove(filepath)
                    print(f"Removed old log file: {filename}")
                    
        except Exception as e:
            print(f"Failed to cleanup old logs: {e}")
    
    def close(self) -> None:
        """Close current log file"""
        if self.current_file:
            self.current_file.close()
            self.current_file = None


class DataLogger:
    """
    Main data logging manager
    """
    
    def __init__(self, device_id: str = "SolarSurv001", log_directory: str = "logs"):
        self.device_id = device_id
        self.sd_logger = SDCardLogger(log_directory)
        self.sensor_buffer = CircularBuffer(100)
        self.alert_buffer = CircularBuffer(50)
        self.system_buffer = CircularBuffer(25)
        
        # Statistics
        self.total_logs = 0
        self.failed_logs = 0
        
    def log_sensor_reading(self, sensor_data: Dict[str, Any]) -> bool:
        """Log sensor reading"""
        # Add to circular buffer
        self.sensor_buffer.add({
            "timestamp": datetime.now().strftime("%Y%m%d_%H%M%S"),
            "data": sensor_data
        })
        
        # Log to SD card
        success = self.sd_logger.log_sensor_data(sensor_data, self.device_id)
        
        if success:
            self.total_logs += 1
        else:
            self.failed_logs += 1
        
        return success
    
    def log_alert(self, alert_data: Dict[str, Any]) -> bool:
        """Log alert"""
        # Add to circular buffer
        self.alert_buffer.add({
            "timestamp": datetime.now().strftime("%Y%m%d_%H%M%S"),
            "data": alert_data
        })
        
        # Log to SD card
        success = self.sd_logger.log_alert(alert_data, self.device_id)
        
        if success:
            self.total_logs += 1
        else:
            self.failed_logs += 1
        
        return success
    
    def log_system_event(self, event_type: str, event_data: Dict[str, Any]) -> bool:
        """Log system event"""
        event_info = {
            "event_type": event_type,
            "event_data": event_data
        }
        
        # Add to circular buffer
        self.system_buffer.add({
            "timestamp": datetime.now().strftime("%Y%m%d_%H%M%S"),
            "data": event_info
        })
        
        # Log to SD card
        success = self.sd_logger.log_system_event(event_info, self.device_id)
        
        if success:
            self.total_logs += 1
        else:
            self.failed_logs += 1
        
        return success
    
    def get_recent_sensor_data(self, count: int = 10) -> List[Dict[str, Any]]:
        """Get recent sensor data from buffer"""
        return self.sensor_buffer.get_recent(count)
    
    def get_recent_alerts(self, count: int = 10) -> List[Dict[str, Any]]:
        """Get recent alerts from buffer"""
        return self.alert_buffer.get_recent(count)
    
    def get_recent_system_events(self, count: int = 5) -> List[Dict[str, Any]]:
        """Get recent system events from buffer"""
        return self.system_buffer.get_recent(count)
    
    def export_data(self, start_time: Optional[str] = None, end_time: Optional[str] = None) -> List[LogEntry]:
        """Export data from SD card logs"""
        log_files = self.sd_logger.get_log_files()
        all_entries = []
        
        for filename in log_files:
            entries = self.sd_logger.read_log_file(filename)
            
            # Filter by time range if specified
            if start_time or end_time:
                filtered_entries = []
                for entry in entries:
                    if start_time and entry.timestamp < start_time:
                        continue
                    if end_time and entry.timestamp > end_time:
                        continue
                    filtered_entries.append(entry)
                entries = filtered_entries
            
            all_entries.extend(entries)
        
        return all_entries
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get logging statistics"""
        return {
            "device_id": self.device_id,
            "total_logs": self.total_logs,
            "failed_logs": self.failed_logs,
            "success_rate": (self.total_logs / (self.total_logs + self.failed_logs)) * 100 if (self.total_logs + self.failed_logs) > 0 else 0,
            "buffer_sizes": {
                "sensor_data": self.sensor_buffer.size(),
                "alerts": self.alert_buffer.size(),
                "system_events": self.system_buffer.size()
            },
            "log_files": len(self.sd_logger.get_log_files())
        }
    
    def cleanup(self) -> None:
        """Cleanup old logs and compress files"""
        self.sd_logger.compress_old_logs()
        self.sd_logger.cleanup_old_logs()
    
    def close(self) -> None:
        """Close data logger"""
        self.sd_logger.close()


if __name__ == "__main__":
    # Test data logger
    print("Data Logger Test")
    print("================")
    
    logger = DataLogger("TestDevice001")
    
    # Test sensor data logging
    print("Testing sensor data logging...")
    for i in range(5):
        sensor_data = {
            "temperature": {"temperature": 36.5 + i * 0.1},
            "emergency_button": {"pressed": False},
            "potentiometer": {"heart_rate": 70 + i},
            "battery": {"level_percent": 90.0 - i * 2}
        }
        
        success = logger.log_sensor_reading(sensor_data)
        print(f"Sensor log {i+1}: {'Success' if success else 'Failed'}")
        time.sleep(0.1)
    
    # Test alert logging
    print("\nTesting alert logging...")
    alert_data = {
        "alert_type": "TEMP_HIGH",
        "severity": "HIGH",
        "message": "High temperature detected",
        "value": 39.2,
        "threshold": 38.5
    }
    
    success = logger.log_alert(alert_data)
    print(f"Alert log: {'Success' if success else 'Failed'}")
    
    # Test system event logging
    print("\nTesting system event logging...")
    logger.log_system_event("STARTUP", {"version": "1.0", "timestamp": time.time()})
    logger.log_system_event("CONFIG_CHANGE", {"threshold": "temp_max", "old_value": 38.0, "new_value": 38.5})
    
    # Show recent data
    print("\nRecent sensor data:")
    recent_sensors = logger.get_recent_sensor_data(3)
    for data in recent_sensors:
        print(f"  {data['timestamp']}: {data['data']}")
    
    print("\nRecent alerts:")
    recent_alerts = logger.get_recent_alerts(1)
    for alert in recent_alerts:
        print(f"  {alert['timestamp']}: {alert['data']}")
    
    # Show statistics
    stats = logger.get_statistics()
    print(f"\nStatistics:")
    print(f"  Total logs: {stats['total_logs']}")
    print(f"  Failed logs: {stats['failed_logs']}")
    print(f"  Success rate: {stats['success_rate']:.1f}%")
    print(f"  Buffer sizes: {stats['buffer_sizes']}")
    print(f"  Log files: {stats['log_files']}")
    
    # Cleanup and close
    logger.cleanup()
    logger.close()
    
    print("\nData logger test completed")
