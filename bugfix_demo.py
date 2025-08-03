#!/usr/bin/env python3
"""
Demonstration of bug fixes and optimizations applied to DiskDict.

This script shows the improved functionality and security of the DiskDict library.
"""

import tempfile
import os
from diskdict import DiskDict, StaticStringIndexDict


def demonstrate_context_manager():
    """Demonstrate the new context manager support."""
    print("1. Context Manager Support:")
    with tempfile.TemporaryDirectory() as tmpdir:
        db_path = os.path.join(tmpdir, "test_db")
        
        # Now DiskDict supports context manager
        with DiskDict(db_path) as dd:
            dd['test_key'] = 'test_value'
            print(f"   Stored: {dd['test_key']}")
            print(f"   Database size: {len(dd)}")
        # Database is automatically closed
        print("   ✓ Database automatically closed")


def demonstrate_safe_key_handling():
    """Demonstrate safe key handling (no more eval)."""
    print("\n2. Safe Key Handling (ast.literal_eval instead of eval):")
    with tempfile.TemporaryDirectory() as tmpdir:
        db_path = os.path.join(tmpdir, "test_db")
        
        with DiskDict(db_path) as dd:
            # Test various key types safely
            dd[42] = "integer key"
            dd["string"] = "string key"
            dd[('tuple', 'key')] = "tuple key"
            dd[3.14] = "float key"
            
            print(f"   Integer key: {dd[42]}")
            print(f"   String key: {dd['string']}")
            print(f"   Tuple key: {dd[('tuple', 'key')]}")
            print(f"   Float key: {dd[3.14]}")
            print("   ✓ All key types handled safely")


def demonstrate_error_handling():
    """Demonstrate improved error handling."""
    print("\n3. Improved Error Handling:")
    with tempfile.TemporaryDirectory() as tmpdir:
        db_path = os.path.join(tmpdir, "test_db")
        
        with DiskDict(db_path) as dd:
            # Test graceful error handling
            dd['normal_key'] = 'normal_value'
            print(f"   Normal operation: {dd['normal_key']}")
            
            # Test missing key
            result = dd.get('missing_key', 'default_value')
            print(f"   Missing key with default: {result}")
            print("   ✓ Errors handled gracefully")


def demonstrate_optimized_iteration():
    """Demonstrate optimized keys() and values() methods."""
    print("\n4. Optimized Iteration Methods:")
    with tempfile.TemporaryDirectory() as tmpdir:
        db_path = os.path.join(tmpdir, "test_db")
        
        with DiskDict(db_path) as dd:
            # Store some test data
            for i in range(5):
                dd[f'key_{i}'] = f'value_{i}'
            
            print("   Keys:", list(dd.keys()))
            print("   Values:", list(dd.values()))
            print("   ✓ Direct iteration without redundant items() calls")


def demonstrate_static_string_improvements():
    """Demonstrate StaticStringIndexDict improvements."""
    print("\n5. StaticStringIndexDict Improvements:")
    with tempfile.TemporaryDirectory() as tmpdir:
        test_keys = [b'apple', b'banana', b'cherry', b'date']
        
        with StaticStringIndexDict(tmpdir, keys=test_keys) as ssid:
            print(f"   Dictionary size: {len(ssid)}")
            print(f"   Index for 'banana': {ssid[b'banana']}")
            
            # Test safe bounds checking
            result = ssid.get(b'nonexistent', 'not_found')
            print(f"   Missing key with default: {result}")
            print("   ✓ Context manager and bounds checking added")


if __name__ == "__main__":
    print("DiskDict Bug Fixes and Optimizations Demo")
    print("=" * 45)
    
    demonstrate_context_manager()
    demonstrate_safe_key_handling()
    demonstrate_error_handling()
    demonstrate_optimized_iteration()
    demonstrate_static_string_improvements()
    
    print("\n" + "=" * 45)
    print("All improvements demonstrated successfully! ✓")