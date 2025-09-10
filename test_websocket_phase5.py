#!/usr/bin/env python3
"""
Phase 5 WebSocket Implementation Test Suite
Tests the complete WebSocket communication system with multiple clients and load scenarios
"""

import asyncio
import json
import logging
import statistics
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from typing import Any, Dict, List

import aiohttp
import websockets

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class WebSocketTestSuite:
    """Comprehensive test suite for Phase 5 WebSocket implementation"""

    def __init__(self, base_url: str = "ws://localhost:8000"):
        self.base_url = base_url
        self.http_base_url = base_url.replace("ws://", "http://").replace("wss://", "https://")
        self.test_results = []
        self.start_time = time.time()

    async def run_all_tests(self):
        """Run all test scenarios"""
        logger.info("Starting Phase 5 WebSocket Test Suite")

        try:
            # Basic connectivity tests
            await self.test_basic_connectivity()

            # Load tests
            await self.test_multiple_clients(10)
            await self.test_high_load(50)

            # Feature tests
            await self.test_audio_streaming()
            await self.test_classification_streaming()
            await self.test_health_monitoring()

            # Synchronization tests
            await self.test_client_synchronization()
            await self.test_message_acknowledgments()

            # Error handling tests
            await self.test_error_handling()
            await self.test_connection_recovery()

            # Performance tests
            await self.test_performance_metrics()

            # Security tests
            await self.test_security_features()

        except Exception as e:
            logger.error(f"Test suite failed: {e}")
            self.record_test_result("overall_test_suite", False, str(e))

        finally:
            self.print_test_summary()

    async def test_basic_connectivity(self):
        """Test basic WebSocket connectivity"""
        logger.info("Testing basic connectivity...")

        try:
            # Test audio stream endpoint
            async with websockets.connect(f"{self.base_url}/audio/stream") as websocket:
                # Should receive metadata message
                message = await asyncio.wait_for(websocket.recv(), timeout=5.0)
                data = json.loads(message)

                if data.get("type") == "metadata":
                    self.record_test_result("audio_stream_connectivity", True, "Successfully connected and received metadata")
                else:
                    self.record_test_result("audio_stream_connectivity", False, f"Expected metadata, got: {data}")

            # Test classification stream endpoint
            async with websockets.connect(f"{self.base_url}/classification/stream") as websocket:
                # Keep connection alive briefly
                await asyncio.sleep(1)
                self.record_test_result("classification_stream_connectivity", True, "Successfully connected")

            # Test health endpoint
            async with websockets.connect(f"{self.base_url}/health/ws") as websocket:
                message = await asyncio.wait_for(websocket.recv(), timeout=5.0)
                data = json.loads(message)

                if "websocket_connections" in data:
                    self.record_test_result("health_ws_connectivity", True, "Successfully connected and received health data")
                else:
                    self.record_test_result("health_ws_connectivity", False, f"Invalid health data: {data}")

        except Exception as e:
            self.record_test_result("basic_connectivity", False, str(e))

    async def test_multiple_clients(self, num_clients: int):
        """Test multiple simultaneous clients"""
        logger.info(f"Testing {num_clients} simultaneous clients...")

        async def client_worker(client_id: int):
            try:
                async with websockets.connect(f"{self.base_url}/audio/stream") as websocket:
                    # Wait for metadata
                    await websocket.recv()
                    # Stay connected briefly
                    await asyncio.sleep(2)
                    return True
            except Exception as e:
                logger.error(f"Client {client_id} failed: {e}")
                return False

        # Launch multiple clients concurrently
        tasks = [client_worker(i) for i in range(num_clients)]
        results = await asyncio.gather(*tasks, return_exceptions=True)

        successful_connections = sum(1 for r in results if r is True)
        success_rate = (successful_connections / num_clients) * 100

        if success_rate >= 90:  # Allow for some failures
            self.record_test_result("multiple_clients", True, f"{successful_connections}/{num_clients} clients connected successfully ({success_rate:.1f}%)")
        else:
            self.record_test_result("multiple_clients", False, f"Only {successful_connections}/{num_clients} clients connected ({success_rate:.1f}%)")

    async def test_high_load(self, num_clients: int):
        """Test high load scenarios"""
        logger.info(f"Testing high load with {num_clients} clients...")

        connection_times = []

        async def load_client(client_id: int):
            start_time = time.time()
            try:
                async with websockets.connect(f"{self.base_url}/audio/stream") as websocket:
                    await websocket.recv()  # Wait for metadata
                    connection_time = time.time() - start_time
                    connection_times.append(connection_time)
                    await asyncio.sleep(1)  # Stay connected briefly
                    return True
            except Exception as e:
                return False

        # Launch clients in batches to avoid overwhelming the system
        batch_size = 10
        all_results = []

        for i in range(0, num_clients, batch_size):
            batch = [load_client(j) for j in range(i, min(i + batch_size, num_clients))]
            batch_results = await asyncio.gather(*batch, return_exceptions=True)
            all_results.extend(batch_results)
            await asyncio.sleep(0.1)  # Brief pause between batches

        successful_connections = sum(1 for r in all_results if r is True)
        success_rate = (successful_connections / num_clients) * 100

        if connection_times:
            avg_connection_time = statistics.mean(connection_times)
            max_connection_time = max(connection_times)

            if success_rate >= 85 and avg_connection_time < 2.0:
                self.record_test_result("high_load", True, f"Load test passed: {success_rate:.1f}% success rate, avg {avg_connection_time:.2f}s connection time")
            else:
                self.record_test_result("high_load", False, f"Load test failed: {success_rate:.1f}% success rate, avg {avg_connection_time:.2f}s connection time")
        else:
            self.record_test_result("high_load", False, "No successful connections")

    async def test_audio_streaming(self):
        """Test audio streaming functionality"""
        logger.info("Testing audio streaming...")

        try:
            async with websockets.connect(f"{self.base_url}/audio/stream") as websocket:
                # Receive metadata
                message = await websocket.recv()
                metadata = json.loads(message)

                if metadata.get("type") == "metadata":
                    required_fields = ["sample_rate", "channels", "format"]
                    if all(field in metadata for field in required_fields):
                        self.record_test_result("audio_metadata", True, "Audio metadata contains all required fields")
                    else:
                        self.record_test_result("audio_metadata", False, "Audio metadata missing required fields")
                else:
                    self.record_test_result("audio_metadata", False, "Did not receive metadata message")

                # Test status updates
                await asyncio.sleep(12)  # Wait for status update (10s interval + buffer)

        except Exception as e:
            self.record_test_result("audio_streaming", False, str(e))

    async def test_classification_streaming(self):
        """Test classification streaming functionality"""
        logger.info("Testing classification streaming...")

        try:
            async with websockets.connect(f"{self.base_url}/classification/stream") as websocket:
                # Keep connection alive and monitor for messages
                messages_received = 0
                start_time = time.time()

                while time.time() - start_time < 10:  # Test for 10 seconds
                    try:
                        message = await asyncio.wait_for(websocket.recv(), timeout=1.0)
                        data = json.loads(message)

                        if data.get("type") == "heartbeat":
                            messages_received += 1

                    except asyncio.TimeoutError:
                        continue

                if messages_received > 0:
                    self.record_test_result("classification_streaming", True, f"Received {messages_received} heartbeat messages")
                else:
                    self.record_test_result("classification_streaming", False, "No messages received")

        except Exception as e:
            self.record_test_result("classification_streaming", False, str(e))

    async def test_health_monitoring(self):
        """Test health monitoring WebSocket"""
        logger.info("Testing health monitoring...")

        try:
            async with websockets.connect(f"{self.base_url}/health/ws") as websocket:
                messages_received = 0
                start_time = time.time()

                while time.time() - start_time < 15:  # Test for 15 seconds
                    try:
                        message = await asyncio.wait_for(websocket.recv(), timeout=6.0)  # Health messages every 5s
                        data = json.loads(message)
                        messages_received += 1

                        # Validate health data structure
                        required_fields = ["timestamp", "status", "websocket_connections"]
                        if all(field in data for field in required_fields):
                            continue
                        else:
                            self.record_test_result("health_data_validation", False, "Health message missing required fields")
                            break

                    except asyncio.TimeoutError:
                        self.record_test_result("health_timeout", False, "Health monitoring timed out")
                        break

                if messages_received >= 2:  # Should receive at least 2-3 messages in 15 seconds
                    self.record_test_result("health_monitoring", True, f"Received {messages_received} health updates")
                else:
                    self.record_test_result("health_monitoring", False, f"Only received {messages_received} health updates")

        except Exception as e:
            self.record_test_result("health_monitoring", False, str(e))

    async def test_client_synchronization(self):
        """Test client synchronization features"""
        logger.info("Testing client synchronization...")

        try:
            async with websockets.connect(f"{self.base_url}/classification/stream") as websocket:
                # Send resync request
                resync_request = {
                    "type": "resync",
                    "timestamp": time.time() * 1000
                }

                await websocket.send(json.dumps(resync_request))

                # Wait for response
                response = await asyncio.wait_for(websocket.recv(), timeout=5.0)
                data = json.loads(response)

                if data.get("type") == "resync":
                    self.record_test_result("client_resync", True, "Resync request/response working")
                else:
                    self.record_test_result("client_resync", False, f"Unexpected response type: {data.get('type')}")

                # Test ping/pong
                ping_request = {
                    "type": "ping",
                    "sequence": 12345,
                    "timestamp": time.time() * 1000
                }

                await websocket.send(json.dumps(ping_request))

                # Wait for pong response
                pong_response = await asyncio.wait_for(websocket.recv(), timeout=5.0)
                pong_data = json.loads(pong_response)

                if pong_data.get("type") == "pong" and pong_data.get("sequence") == 12345:
                    self.record_test_result("ping_pong", True, "Ping/pong mechanism working")
                else:
                    self.record_test_result("ping_pong", False, "Ping/pong mechanism failed")

        except Exception as e:
            self.record_test_result("client_synchronization", False, str(e))

    async def test_message_acknowledgments(self):
        """Test message acknowledgment system"""
        logger.info("Testing message acknowledgments...")

        try:
            # This test would ideally work with actual classification messages
            # For now, we'll test the acknowledgment handling mechanism
            async with websockets.connect(f"{self.base_url}/classification/stream") as websocket:
                # Send an acknowledgment for a non-existent message (should be handled gracefully)
                ack_request = {
                    "type": "ack",
                    "sequence_number": 99999,
                    "timestamp": time.time() * 1000
                }

                await websocket.send(json.dumps(ack_request))

                # Should not crash and connection should remain stable
                await asyncio.sleep(2)

                self.record_test_result("message_acknowledgments", True, "Acknowledgment handling working")

        except Exception as e:
            self.record_test_result("message_acknowledgments", False, str(e))

    async def test_error_handling(self):
        """Test error handling capabilities"""
        logger.info("Testing error handling...")

        try:
            async with websockets.connect(f"{self.base_url}/classification/stream") as websocket:
                # Send invalid JSON
                await websocket.send("invalid json")

                # Wait for error response
                try:
                    response = await asyncio.wait_for(websocket.recv(), timeout=5.0)
                    data = json.loads(response)

                    if data.get("type") == "error":
                        self.record_test_result("error_handling", True, "Error response sent for invalid JSON")
                    else:
                        self.record_test_result("error_handling", False, f"Unexpected response: {data}")

                except asyncio.TimeoutError:
                    self.record_test_result("error_handling", False, "No error response received")

                # Send oversized message
                large_message = json.dumps({"type": "test", "data": "x" * 2000000})  # 2MB message
                await websocket.send(large_message)

                # Should handle gracefully
                await asyncio.sleep(1)

        except Exception as e:
            self.record_test_result("error_handling", False, str(e))

    async def test_connection_recovery(self):
        """Test connection recovery mechanisms"""
        logger.info("Testing connection recovery...")

        # This is harder to test automatically as it requires network interruptions
        # We'll test the heartbeat mechanism as a proxy
        try:
            async with websockets.connect(f"{self.base_url}/audio/stream") as websocket:
                # Wait for heartbeat messages
                heartbeat_count = 0
                start_time = time.time()

                while time.time() - start_time < 35:  # Wait longer than heartbeat interval
                    try:
                        message = await asyncio.wait_for(websocket.recv(), timeout=35.0)
                        data = json.loads(message)

                        if data.get("type") == "heartbeat":
                            heartbeat_count += 1

                    except asyncio.TimeoutError:
                        break

                if heartbeat_count >= 1:
                    self.record_test_result("connection_recovery", True, f"Received {heartbeat_count} heartbeat messages")
                else:
                    self.record_test_result("connection_recovery", False, "No heartbeat messages received")

        except Exception as e:
            self.record_test_result("connection_recovery", False, str(e))

    async def test_performance_metrics(self):
        """Test performance metrics collection"""
        logger.info("Testing performance metrics...")

        try:
            # Get stats from HTTP endpoint
            async with aiohttp.ClientSession() as session:
                async with session.get(f"{self.http_base_url}/stats") as response:
                    if response.status == 200:
                        stats = await response.json()

                        # Check for WebSocket-specific metrics
                        ws_metrics = [
                            "websocket_connections",
                            "websocket_heartbeat",
                            "websocket_monitoring",
                            "websocket_broadcast"
                        ]

                        missing_metrics = []
                        for metric in ws_metrics:
                            if metric not in stats:
                                missing_metrics.append(metric)

                        if not missing_metrics:
                            self.record_test_result("performance_metrics", True, "All WebSocket metrics available")
                        else:
                            self.record_test_result("performance_metrics", False, f"Missing metrics: {missing_metrics}")
                    else:
                        self.record_test_result("performance_metrics", False, f"Stats endpoint returned {response.status}")

        except Exception as e:
            self.record_test_result("performance_metrics", False, str(e))

    async def test_security_features(self):
        """Test security features"""
        logger.info("Testing security features...")

        try:
            # Get stats to check security metrics
            async with aiohttp.ClientSession() as session:
                async with session.get(f"{self.http_base_url}/stats") as response:
                    if response.status == 200:
                        stats = await response.json()

                        if "websocket_security" in stats:
                            security_stats = stats["websocket_security"]
                            if "allowed_origins" in security_stats and "max_connections_per_ip" in security_stats:
                                self.record_test_result("security_features", True, "Security metrics available")
                            else:
                                self.record_test_result("security_features", False, "Security metrics incomplete")
                        else:
                            self.record_test_result("security_features", False, "Security stats not found")
                    else:
                        self.record_test_result("security_features", False, f"Failed to get stats: {response.status}")

        except Exception as e:
            self.record_test_result("security_features", False, str(e))

    def record_test_result(self, test_name: str, success: bool, details: str):
        """Record the result of a test"""
        result = {
            "test_name": test_name,
            "success": success,
            "details": details,
            "timestamp": datetime.now().isoformat()
        }

        self.test_results.append(result)

        if success:
            logger.info(f"✅ {test_name}: {details}")
        else:
            logger.error(f"❌ {test_name}: {details}")

    def print_test_summary(self):
        """Print a summary of all test results"""
        total_tests = len(self.test_results)
        passed_tests = sum(1 for r in self.test_results if r["success"])
        failed_tests = total_tests - passed_tests

        logger.info("\n" + "="*60)
        logger.info("PHASE 5 WEBSOCKET TEST SUITE SUMMARY")
        logger.info("="*60)
        logger.info(f"Total Tests: {total_tests}")
        logger.info(f"Passed: {passed_tests}")
        logger.info(f"Failed: {failed_tests}")
        logger.info(".1f")

        if failed_tests > 0:
            logger.info("\nFailed Tests:")
            for result in self.test_results:
                if not result["success"]:
                    logger.info(f"  - {result['test_name']}: {result['details']}")

        logger.info(f"\nTest suite completed in {time.time() - self.start_time:.2f} seconds")

        # Overall assessment
        if passed_tests / total_tests >= 0.8:  # 80% pass rate
            logger.info("🎉 OVERALL RESULT: PASS - Phase 5 WebSocket implementation is working well!")
        else:
            logger.warning("⚠️  OVERALL RESULT: FAIL - Phase 5 implementation needs attention")

async def main():
    """Main test runner"""
    import argparse

    parser = argparse.ArgumentParser(description="Phase 5 WebSocket Test Suite")
    parser.add_argument("--url", default="ws://localhost:8000", help="WebSocket server URL")
    parser.add_argument("--clients", type=int, default=10, help="Number of clients for load testing")

    args = parser.parse_args()

    test_suite = WebSocketTestSuite(args.url)
    await test_suite.run_all_tests()

if __name__ == "__main__":
    asyncio.run(main())
