"""
Test suite for guardprint library.
Run with: pytest test_guardprint.py -v
"""

import io
import sys
import pytest
from guardprint import GuardPrint, gprint, trace, diff, timer, config, clear_history, _ColorCodes


class TestBasicPrinting:
    """Test basic printing functionality."""
    
    def test_simple_variable(self):
        """Test printing a simple variable."""
        output = io.StringIO()
        gp = GuardPrint(output=output, use_color=False)
        
        x = 42
        gp.gprint(x)
        
        result = output.getvalue()
        assert "x = 42" in result
        assert "test_guardprint.py" in result
    
    def test_dict_printing(self):
        """Test pretty-printing dictionaries."""
        output = io.StringIO()
        gp = GuardPrint(output=output, use_color=False)
        
        data = {"name": "Alice", "age": 30}
        gp.gprint(data)
        
        result = output.getvalue()
        assert "data" in result
        assert "name" in result
        assert "Alice" in result
    
    def test_list_printing(self):
        """Test pretty-printing lists."""
        output = io.StringIO()
        gp = GuardPrint(output=output, use_color=False)
        
        items = [1, 2, 3, 4, 5]
        gp.gprint(items)
        
        result = output.getvalue()
        assert "items" in result
        assert "[1, 2, 3, 4, 5]" in result
    
    def test_multiple_arguments(self):
        """Test printing multiple arguments."""
        output = io.StringIO()
        gp = GuardPrint(output=output, use_color=False)
        
        a = 10
        b = "hello"
        c = 3.14
        
        gp.gprint(a, b, c)
        
        result = output.getvalue()
        assert "[1]" in result
        assert "[2]" in result
        assert "[3]" in result
        assert "10" in result
        assert "hello" in result
        assert "3.14" in result
    
    def test_none_value(self):
        """Test printing None."""
        output = io.StringIO()
        gp = GuardPrint(output=output, use_color=False)
        
        x = None
        gp.gprint(x)
        
        result = output.getvalue()
        assert "None" in result
    
    def test_boolean_values(self):
        """Test printing booleans."""
        output = io.StringIO()
        gp = GuardPrint(output=output, use_color=False)
        
        x = True
        gp.gprint(x)
        
        result = output.getvalue()
        assert "True" in result
    
    def test_string_value(self):
        """Test printing strings."""
        output = io.StringIO()
        gp = GuardPrint(output=output, use_color=False)
        
        msg = "Hello, World!"
        gp.gprint(msg)
        
        result = output.getvalue()
        assert "Hello, World!" in result


class TestContextInformation:
    """Test context information display."""
    
    def test_file_context(self):
        """Test file name is shown."""
        output = io.StringIO()
        gp = GuardPrint(output=output, use_color=False, use_context=True)
        
        x = 100
        gp.gprint(x)
        
        result = output.getvalue()
        assert ".py" in result  # File extension present
    
    def test_no_context(self):
        """Test context can be disabled."""
        output = io.StringIO()
        gp = GuardPrint(output=output, use_color=False, use_context=False)
        
        x = 100
        gp.gprint(x)
        
        result = output.getvalue()
        assert "=" in result  # Variable assignment shown
        # File context should not be in the first line
        lines = result.split('\n')
        assert ".py" not in lines[0]
    
    def test_timestamp(self):
        """Test timestamp is shown."""
        output = io.StringIO()
        gp = GuardPrint(output=output, use_color=False, use_timestamps=True)
        
        x = 100
        gp.gprint(x)
        
        result = output.getvalue()
        # Should contain time format HH:MM:SS.mmm
        import re
        assert re.search(r'\d{2}:\d{2}:\d{2}\.\d{3}', result)
    
    def test_no_timestamp(self):
        """Test timestamp can be disabled."""
        output = io.StringIO()
        gp = GuardPrint(output=output, use_color=False, use_timestamps=False)
        
        x = 100
        gp.gprint(x)
        
        result = output.getvalue()
        # Should not contain time format
        import re
        assert not re.search(r'\d{2}:\d{2}:\d{2}', result)


class TestChangeTracking:
    """Test change detection functionality."""
    
    def test_detect_change(self):
        """Test detecting value changes."""
        output = io.StringIO()
        gp = GuardPrint(output=output, use_color=False, track_changes=True)
        
        x = 10
        gp.gprint(x)
        output.truncate(0)
        output.seek(0)
        
        x = 20
        gp.gprint(x)
        
        result = output.getvalue()
        assert "CHANGED" in result
        assert "10" in result
        assert "20" in result
        assert "→" in result
    
    def test_no_change_detection(self):
        """Test change detection can be disabled."""
        output = io.StringIO()
        gp = GuardPrint(output=output, use_color=False, track_changes=False)
        
        x = 10
        gp.gprint(x)
        
        x = 20
        gp.gprint(x)
        
        # Both outputs should show full context, not just change
        result = output.getvalue()
        assert result.count("x = 20") == 1
    
    def test_no_change_when_same_value(self):
        """Test no change message when value stays the same."""
        output = io.StringIO()
        gp = GuardPrint(output=output, use_color=False, track_changes=True)
        
        x = 10
        gp.gprint(x)
        output.truncate(0)
        output.seek(0)
        
        x = 10  # Same value
        gp.gprint(x)
        
        result = output.getvalue()
        assert "CHANGED" not in result
        assert "=" in result  # Normal print
    
    def test_clear_history(self):
        """Test clearing history."""
        output = io.StringIO()
        gp = GuardPrint(output=output, use_color=False, track_changes=True)
        
        x = 10
        gp.gprint(x)
        
        gp.clear_history()
        output.truncate(0)
        output.seek(0)
        
        x = 20
        gp.gprint(x)
        
        result = output.getvalue()
        # After clearing, should not show change
        assert "CHANGED" not in result


class TestConfiguration:
    """Test configuration functionality."""
    
    def test_config_update(self):
        """Test updating configuration."""
        output = io.StringIO()
        gp = GuardPrint(output=output, use_color=True)
        
        gp.config(use_color=False)
        assert gp.use_color is False
    
    def test_multiple_config(self):
        """Test updating multiple config options."""
        output = io.StringIO()
        gp = GuardPrint(output=output)
        
        gp.config(use_timestamps=False, use_context=False, track_changes=False)
        
        assert gp.use_timestamps is False
        assert gp.use_context is False
        assert gp.track_changes is False


class TestTrace:
    """Test trace functionality."""
    
    def test_trace_output(self):
        """Test trace shows call stack."""
        output = io.StringIO()
        gp = GuardPrint(output=output, use_color=False)
        
        gp.trace()
        
        result = output.getvalue()
        assert "Call Stack" in result
        assert "test_trace_output" in result
    
    def test_trace_with_label(self):
        """Test trace with custom label."""
        output = io.StringIO()
        gp = GuardPrint(output=output, use_color=False)
        
        gp.trace("MY_POINT")
        
        result = output.getvalue()
        assert "MY_POINT" in result


class TestDiff:
    """Test diff functionality."""
    
    def test_diff_dicts_no_change(self):
        """Test diff on identical dicts."""
        output = io.StringIO()
        gp = GuardPrint(output=output, use_color=False)
        
        d1 = {"a": 1, "b": 2}
        d2 = {"a": 1, "b": 2}
        
        gp.diff(d1, d2)
        
        result = output.getvalue()
        assert "No differences" in result
    
    def test_diff_dicts_with_changes(self):
        """Test diff on modified dicts."""
        output = io.StringIO()
        gp = GuardPrint(output=output, use_color=False)
        
        d1 = {"a": 1, "b": 2}
        d2 = {"a": 1, "b": 3, "c": 4}
        
        gp.diff(d1, d2)
        
        result = output.getvalue()
        assert "b" in result
        assert "was:" in result or "now:" in result
    
    def test_diff_lists(self):
        """Test diff on lists."""
        output = io.StringIO()
        gp = GuardPrint(output=output, use_color=False)
        
        l1 = [1, 2, 3]
        l2 = [1, 2, 4]
        
        gp.diff(l1, l2)
        
        result = output.getvalue()
        assert "Length:" in result
        assert "Index" in result
    
    def test_diff_type_mismatch(self):
        """Test diff on different types."""
        output = io.StringIO()
        gp = GuardPrint(output=output, use_color=False)
        
        gp.diff([1, 2, 3], {"a": 1})
        
        result = output.getvalue()
        assert "Type mismatch" in result


class TestTimer:
    """Test timer functionality."""
    
    def test_timer_basic(self):
        """Test basic timer operation."""
        output = io.StringIO()
        gp = GuardPrint(output=output, use_color=False)
        
        gp.timer("test", "start")
        
        import time
        time.sleep(0.01)
        
        elapsed = gp.timer("test", "end")
        
        result = output.getvalue()
        assert "Timer [test]" in result
        assert elapsed is not None
        assert elapsed >= 0.01
    
    def test_timer_lap(self):
        """Test timer lap functionality."""
        output = io.StringIO()
        gp = GuardPrint(output=output, use_color=False)
        
        gp.timer("test", "start")
        
        import time
        time.sleep(0.005)
        
        lap1 = gp.timer("test", "lap")
        
        time.sleep(0.005)
        
        lap2 = gp.timer("test", "lap")
        
        result = output.getvalue()
        assert "lap" in result.lower()
        assert lap1 is not None
        assert lap2 is not None
    
    def test_timer_not_found(self):
        """Test timer when not started."""
        output = io.StringIO()
        gp = GuardPrint(output=output, use_color=False)
        
        result = gp.timer("nonexistent", "end")
        
        assert result is None
        assert "not found" in output.getvalue().lower()


class TestFormatting:
    """Test value formatting."""
    
    def test_complex_nested_structure(self):
        """Test formatting complex nested structures."""
        output = io.StringIO()
        gp = GuardPrint(output=output, use_color=False)
        
        data = {
            "users": [
                {"id": 1, "name": "Alice", "active": True},
                {"id": 2, "name": "Bob", "active": False},
            ],
            "count": 2,
            "metadata": None,
        }
        
        gp.gprint(data)
        
        result = output.getvalue()
        assert "users" in result
        assert "Alice" in result
        assert "count" in result
    
    def test_disable_pretty_print(self):
        """Test disabling pretty print."""
        output = io.StringIO()
        gp = GuardPrint(output=output, use_color=False, pretty_print=False)
        
        data = {"a": 1, "b": 2}
        gp.gprint(data)
        
        result = output.getvalue()
        # Should still print, just not pretty
        assert "a" in result or "1" in result


class TestColorHandling:
    """Test color functionality."""
    
    def test_color_disabled(self):
        """Test color can be disabled."""
        output = io.StringIO()
        gp = GuardPrint(output=output, use_color=False)
        
        x = 42
        gp.gprint(x)
        
        result = output.getvalue()
        # Should not contain ANSI codes
        assert "\033[" not in result
    
    def test_color_strip(self):
        """Test color code stripping."""
        colored = "\033[32mgreen\033[0m"
        stripped = _ColorCodes.strip(colored)
        assert stripped == "green"


class TestGlobalFunctions:
    """Test global function interface."""
    
    def test_global_gprint(self):
        """Test global gprint function exists and works."""
        # Should not raise
        from guardprint import gprint as gp_func
        # Just verify it's callable
        assert callable(gp_func)
    
    def test_global_trace(self):
        """Test global trace function."""
        from guardprint import trace as trace_func
        assert callable(trace_func)
    
    def test_global_diff(self):
        """Test global diff function."""
        from guardprint import diff as diff_func
        assert callable(diff_func)
    
    def test_global_timer(self):
        """Test global timer function."""
        from guardprint import timer as timer_func
        assert callable(timer_func)
    
    def test_global_config(self):
        """Test global config function."""
        from guardprint import config as config_func
        assert callable(config_func)
    
    def test_global_clear_history(self):
        """Test global clear_history function."""
        from guardprint import clear_history as ch_func
        assert callable(ch_func)


class TestEdgeCases:
    """Test edge cases and error handling."""
    
    def test_empty_dict(self):
        """Test printing empty dict."""
        output = io.StringIO()
        gp = GuardPrint(output=output, use_color=False)
        
        d = {}
        gp.gprint(d)
        
        result = output.getvalue()
        assert "d" in result or "{}" in result
    
    def test_empty_list(self):
        """Test printing empty list."""
        output = io.StringIO()
        gp = GuardPrint(output=output, use_color=False)
        
        l = []
        gp.gprint(l)
        
        result = output.getvalue()
        assert "l" in result or "[]" in result
    
    def test_very_large_value(self):
        """Test printing very large values."""
        output = io.StringIO()
        gp = GuardPrint(output=output, use_color=False)
        
        huge = [i for i in range(1000)]
        gp.gprint(huge)
        
        result = output.getvalue()
        assert "huge" in result
    
    def test_unicode_strings(self):
        """Test printing unicode strings."""
        output = io.StringIO()
        gp = GuardPrint(output=output, use_color=False)
        
        text = "Hello 世界 🌍"
        gp.gprint(text)
        
        result = output.getvalue()
        assert "Hello" in result
        assert "世界" in result
    
    def test_no_arguments(self):
        """Test gprint with no arguments."""
        output = io.StringIO()
        gp = GuardPrint(output=output, use_color=False)
        
        gp.gprint()  # Should not crash
        
        result = output.getvalue()
        # Should produce no output or minimal output
        assert len(result) < 50


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
