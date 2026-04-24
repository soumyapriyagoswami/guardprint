"""
examples.py - Comprehensive examples of guardprint usage
Run with: python examples.py
"""

from guardprint import gprint, trace, diff, timer, config, clear_history, GuardPrint
import time
import json


def example_1_basic_usage():
    """Example 1: Basic Usage"""
    print("\n" + "="*70)
    print("EXAMPLE 1: Basic Usage")
    print("="*70)
    
    # Simple variables
    x = 10
    gprint(x)
    
    name = "Alice"
    gprint(name)
    
    # Multiple variables
    a, b, c = 1, 2, 3
    gprint(a, b, c)


def example_2_complex_objects():
    """Example 2: Complex Objects & Pretty Printing"""
    print("\n" + "="*70)
    print("EXAMPLE 2: Complex Objects & Pretty Printing")
    print("="*70)
    
    # Dictionary
    user = {
        "id": 1,
        "name": "Alice",
        "email": "alice@example.com",
        "roles": ["admin", "user"],
        "metadata": {
            "created_at": "2024-01-01",
            "last_login": "2024-01-15",
        }
    }
    gprint(user)
    
    # List of objects
    users = [
        {"name": "Alice", "age": 30},
        {"name": "Bob", "age": 25},
        {"name": "Charlie", "age": 35},
    ]
    gprint(users)


def example_3_change_tracking():
    """Example 3: Change Detection"""
    print("\n" + "="*70)
    print("EXAMPLE 3: Change Detection")
    print("="*70)
    
    print("\nFirst call:")
    counter = 0
    gprint(counter)
    
    print("\nIncrement and print (should show CHANGED):")
    counter = 1
    gprint(counter)
    
    print("\nIncrement again:")
    counter = 2
    gprint(counter)
    
    print("\nSame value (no change message):")
    counter = 2
    gprint(counter)
    
    print("\nClear history and change again:")
    clear_history()
    counter = 3
    gprint(counter)


def example_4_trace():
    """Example 4: Call Stack Tracing"""
    print("\n" + "="*70)
    print("EXAMPLE 4: Call Stack Tracing")
    print("="*70)
    
    def level_3():
        trace("At level 3")
    
    def level_2():
        level_3()
    
    def level_1():
        level_2()
    
    level_1()


def example_5_diff():
    """Example 5: Object Diffing"""
    print("\n" + "="*70)
    print("EXAMPLE 5: Object Diffing")
    print("="*70)
    
    # Dictionary diff
    print("\n--- Dictionary Diff ---")
    old_config = {
        "debug": False,
        "port": 8080,
        "timeout": 30,
        "max_connections": 100,
    }
    
    new_config = {
        "debug": True,
        "port": 8080,
        "timeout": 60,
        "workers": 4,
    }
    
    diff(old_config, new_config, label="Configuration Changes")
    
    # List diff
    print("\n--- List Diff ---")
    old_items = [1, 2, 3, 4]
    new_items = [1, 2, 5, 4, 6, 7]
    
    diff(old_items, new_items, label="Items List Changes")


def example_6_timer():
    """Example 6: Performance Timing"""
    print("\n" + "="*70)
    print("EXAMPLE 6: Performance Timing")
    print("="*70)
    
    # Simple timing
    print("\n--- Simple Timing ---")
    timer("operation", "start")
    time.sleep(0.5)
    timer("operation", "end")
    
    # Lap timing
    print("\n--- Lap Timing ---")
    timer("process", "start")
    
    time.sleep(0.2)
    timer("process", "lap")
    
    time.sleep(0.3)
    timer("process", "lap")
    
    time.sleep(0.1)
    timer("process", "end")
    
    # Multiple timers
    print("\n--- Multiple Timers ---")
    for i in range(3):
        timer(f"task_{i}", "start")
        time.sleep(0.1 * (i + 1))
        timer(f"task_{i}", "end")


def example_7_configuration():
    """Example 7: Configuration Options"""
    print("\n" + "="*70)
    print("EXAMPLE 7: Configuration Options")
    print("="*70)
    
    data = {"key": "value", "nested": [1, 2, 3]}
    
    # Default with colors and context
    print("\n--- Default Configuration ---")
    gprint(data)
    
    # Disable colors
    print("\n--- Disabled Colors ---")
    config(use_color=False)
    gprint(data)
    
    # Disable timestamps
    print("\n--- Disabled Timestamps ---")
    config(use_timestamps=False)
    gprint(data)
    
    # Disable context
    print("\n--- Disabled Context ---")
    config(use_context=False)
    gprint(data)
    
    # Re-enable for other examples
    config(use_color=True, use_timestamps=True, use_context=True)


def example_8_custom_instance():
    """Example 8: Custom GuardPrint Instance"""
    print("\n" + "="*70)
    print("EXAMPLE 8: Custom GuardPrint Instance")
    print("="*70)
    
    # Create a minimal instance (no timestamps, no colors)
    minimal = GuardPrint(
        use_color=False,
        use_timestamps=False,
        use_context=True,
        pretty_print=True,
        track_changes=False,
    )
    
    print("\n--- Minimal Configuration ---")
    result = {"status": "ok", "data": [1, 2, 3]}
    minimal.gprint(result)
    
    # Create a verbose instance (all features enabled)
    verbose = GuardPrint(
        use_color=True,
        use_timestamps=True,
        use_context=True,
        pretty_print=True,
        track_changes=True,
        max_depth=10,
        width=100,
    )
    
    print("\n--- Verbose Configuration ---")
    verbose.gprint(result)


def example_9_real_world_scenario():
    """Example 9: Real-world Debugging Scenario"""
    print("\n" + "="*70)
    print("EXAMPLE 9: Real-world Scenario - Data Processing")
    print("="*70)
    
    timer("process", "start")
    
    # Load raw data
    raw_data = [
        {"id": 1, "name": "Alice", "salary": 50000},
        {"id": 2, "name": "Bob", "salary": 60000},
        {"id": 3, "name": "Charlie", "salary": 55000},
    ]
    gprint(raw_data)
    
    # Transform data
    processed = [
        {
            **item,
            "salary": int(item["salary"] * 1.1),  # 10% raise
            "bonus": int(item["salary"] * 0.2),   # 20% bonus
        }
        for item in raw_data
    ]
    gprint(processed)
    
    # Show differences
    print("\nChanges:")
    for old, new in zip(raw_data, processed):
        diff(old, new, label=f"Employee {old['id']}")
    
    timer("process", "end")


def example_10_edge_cases():
    """Example 10: Edge Cases"""
    print("\n" + "="*70)
    print("EXAMPLE 10: Edge Cases")
    print("="*70)
    
    # Empty containers
    print("\n--- Empty Containers ---")
    empty_list = []
    gprint(empty_list)
    
    empty_dict = {}
    gprint(empty_dict)
    
    # None
    print("\n--- None Values ---")
    nothing = None
    gprint(nothing)
    
    # Boolean
    print("\n--- Boolean Values ---")
    flag_true = True
    gprint(flag_true)
    
    flag_false = False
    gprint(flag_false)
    
    # Unicode
    print("\n--- Unicode & Special Characters ---")
    unicode_text = "Hello 世界 🌍 🚀"
    gprint(unicode_text)
    
    # Large values
    print("\n--- Large Collections ---")
    large_list = list(range(100))
    gprint(large_list)


def main():
    """Run all examples"""
    print("\n")
    print("╔" + "="*68 + "╗")
    print("║" + " "*68 + "║")
    print("║" + "  GUARDPRINT - Smart Debug Print & Variable Inspector".center(68) + "║")
    print("║" + "  Comprehensive Examples".center(68) + "║")
    print("║" + " "*68 + "║")
    print("╚" + "="*68 + "╝")
    
    try:
        example_1_basic_usage()
        example_2_complex_objects()
        example_3_change_tracking()
        example_4_trace()
        example_5_diff()
        example_6_timer()
        example_7_configuration()
        example_8_custom_instance()
        example_9_real_world_scenario()
        example_10_edge_cases()
        
        print("\n" + "="*70)
        print("✅ All examples completed successfully!")
        print("="*70 + "\n")
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
