"""
guardprint — Smart Debug Print & Variable Inspector
A drop-in replacement for print() with automatic context, pretty-printing, and change tracking.
"""

import inspect
import sys
import json
import pprint
import datetime
import time
from typing import Any, Dict, Optional, Tuple, List
from functools import wraps
from collections import OrderedDict


class _ChangeTracker:
    """Tracks previous values for change detection."""
    
    def __init__(self):
        self.history: Dict[str, Any] = {}
    
    def get_previous(self, key: str) -> Any:
        """Get the previous value for a key."""
        return self.history.get(key)
    
    def store(self, key: str, value: Any) -> None:
        """Store a value in history."""
        try:
            # Store a copy to avoid reference issues
            self.history[key] = self._deep_copy(value)
        except:
            self.history[key] = value
    
    def _deep_copy(self, obj: Any) -> Any:
        """Safe deep copy for common types."""
        if isinstance(obj, dict):
            return {k: self._deep_copy(v) for k, v in obj.items()}
        elif isinstance(obj, (list, tuple)):
            return type(obj)(self._deep_copy(item) for item in obj)
        elif isinstance(obj, set):
            return {self._deep_copy(item) for item in obj}
        else:
            return obj
    
    def clear(self) -> None:
        """Clear all stored history."""
        self.history.clear()


class _ColorCodes:
    """ANSI color codes for terminal output."""
    
    RESET = "\033[0m"
    BOLD = "\033[1m"
    DIM = "\033[2m"
    
    # Foreground colors
    BLACK = "\033[30m"
    RED = "\033[31m"
    GREEN = "\033[32m"
    YELLOW = "\033[33m"
    BLUE = "\033[34m"
    MAGENTA = "\033[35m"
    CYAN = "\033[36m"
    WHITE = "\033[37m"
    
    # Bright colors
    BRIGHT_RED = "\033[91m"
    BRIGHT_GREEN = "\033[92m"
    BRIGHT_YELLOW = "\033[93m"
    BRIGHT_BLUE = "\033[94m"
    BRIGHT_MAGENTA = "\033[95m"
    BRIGHT_CYAN = "\033[96m"
    
    # Background colors
    BG_BLACK = "\033[40m"
    BG_RED = "\033[41m"
    BG_GREEN = "\033[42m"
    BG_YELLOW = "\033[43m"
    BG_BLUE = "\033[44m"
    
    @classmethod
    def strip(cls, text: str) -> str:
        """Remove all color codes from text."""
        import re
        return re.sub(r'\033\[[0-9;]*m', '', text)


class GuardPrint:
    """
    Smart debug print utility with context awareness, pretty-printing, and change tracking.
    """
    
    def __init__(self, 
                 use_color: bool = True,
                 use_timestamps: bool = True,
                 use_context: bool = True,
                 pretty_print: bool = True,
                 track_changes: bool = True,
                 max_depth: int = 5,
                 width: int = 80,
                 output: Optional[Any] = None):
        """
        Initialize GuardPrint.
        
        Args:
            use_color: Enable colored output (auto-detect if terminal supports it)
            use_timestamps: Show timestamps in output
            use_context: Show file, line, function context
            pretty_print: Pretty-print complex objects
            track_changes: Enable change detection between calls
            max_depth: Maximum depth for object traversal
            width: Line width for pretty printing
            output: Output stream (default: sys.stdout)
        """
        # Set output first so _supports_color can use it
        self.output = output or sys.stdout
        self.use_color = use_color and self._supports_color()
        self.use_timestamps = use_timestamps
        self.use_context = use_context
        self.pretty_print = pretty_print
        self.track_changes = track_changes
        self.max_depth = max_depth
        self.width = width
        self._tracker = _ChangeTracker()
        self._timers: Dict[str, float] = {}
    
    def _supports_color(self) -> bool:
        """Check if terminal supports colors."""
        if not hasattr(self.output, 'isatty'):
            return False
        try:
            return self.output.isatty()
        except:
            return False
    
    def _colorize(self, text: str, color: str) -> str:
        """Apply color to text if enabled."""
        if not self.use_color:
            return text
        return f"{color}{text}{_ColorCodes.RESET}"
    
    def _get_caller_info(self, depth: int = 2) -> Tuple[str, int, str]:
        """Get caller's file, line number, and function name."""
        try:
            frame = inspect.currentframe()
            for _ in range(depth):
                if frame is not None:
                    frame = frame.f_back
            
            if frame is None:
                return "unknown", 0, "unknown"
            
            filename = inspect.getframeinfo(frame).filename
            lineno = frame.f_lineno
            funcname = frame.f_code.co_name
            
            # Get just the filename without full path
            filename = filename.split('/')[-1]
            
            return filename, lineno, funcname
        except:
            return "unknown", 0, "unknown"
    
    def _get_variable_name(self, depth: int = 2) -> Optional[str]:
        """Extract variable name from source code."""
        try:
            frame = inspect.currentframe()
            for _ in range(depth):
                if frame is not None:
                    frame = frame.f_back
            
            if frame is None:
                return None
            
            # Get source code
            import linecache
            filename = frame.f_code.co_filename
            lineno = frame.f_lineno
            line = linecache.getline(filename, lineno).strip()
            
            # Try to extract variable name from common patterns
            if 'gprint(' in line:
                start = line.find('gprint(') + 7
                # Find the matching closing parenthesis
                depth = 1
                end = start
                for i in range(start, len(line)):
                    if line[i] == '(':
                        depth += 1
                    elif line[i] == ')':
                        depth -= 1
                        if depth == 0:
                            end = i
                            break
                
                var_name = line[start:end].strip()
                # Clean up any trailing comments or pipes
                var_name = var_name.split('#')[0].strip()
                return var_name if var_name else None
            
            return None
        except:
            return None
    
    def _format_value(self, value: Any, indent: int = 0) -> str:
        """Format a value for pretty printing."""
        if value is None:
            return self._colorize("None", _ColorCodes.BRIGHT_YELLOW)
        elif isinstance(value, bool):
            color = _ColorCodes.BRIGHT_CYAN if value else _ColorCodes.BRIGHT_RED
            return self._colorize(str(value), color)
        elif isinstance(value, (int, float)):
            return self._colorize(str(value), _ColorCodes.BRIGHT_CYAN)
        elif isinstance(value, str):
            return self._colorize(f"'{value}'", _ColorCodes.BRIGHT_GREEN)
        elif isinstance(value, (dict, list, tuple)):
            if not self.pretty_print:
                return repr(value)
            
            # Use pprint for complex structures
            pp = pprint.PrettyPrinter(
                width=self.width,
                depth=self.max_depth,
                compact=False
            )
            return pp.pformat(value)
        else:
            return repr(value)
    
    def _build_header(self, var_name: Optional[str] = None, depth: int = 2) -> str:
        """Build the context header line."""
        parts = []
        
        # Add file:line | function context
        if self.use_context:
            filename, lineno, funcname = self._get_caller_info(depth=depth)
            file_info = f"{filename}:{lineno}"
            context = self._colorize(f"[{file_info} | {funcname}]", _ColorCodes.BLUE)
            parts.append(context)
        
        # Add timestamp
        if self.use_timestamps:
            now = datetime.datetime.now().strftime("%H:%M:%S.%f")[:-3]
            ts = self._colorize(now, _ColorCodes.MAGENTA)
            parts.append(ts)
        
        header = " ".join(parts)
        
        # Add variable name if available
        if var_name:
            var_label = self._colorize(var_name, _ColorCodes.BRIGHT_YELLOW) + self._colorize(" =", _ColorCodes.BOLD)
            return f"{header}\n{var_label}"
        
        return header
    
    def _detect_change(self, var_name: str, current_value: Any) -> Optional[str]:
        """Check if a variable has changed and return a change message."""
        if not self.track_changes or not var_name:
            return None
        
        previous = self._tracker.get_previous(var_name)
        
        if previous is None:
            # First time seeing this variable
            self._tracker.store(var_name, current_value)
            return None
        
        # Check if value changed
        if previous == current_value:
            return None
        
        # Format the change message
        change_msg = f"{self._colorize('✎ CHANGED', _ColorCodes.BRIGHT_MAGENTA)}: {previous} {self._colorize('→', _ColorCodes.BOLD)} {current_value}"
        
        # Store new value
        self._tracker.store(var_name, current_value)
        
        return change_msg
    
    def gprint(self, *args, **kwargs) -> None:
        """
        Smart print with context, pretty-printing, and change tracking.
        
        Usage:
            gprint(variable)                    # Single variable with auto-detection
            gprint(var1, var2, var3)           # Multiple variables
            gprint("message")                  # String message
            gprint(x, y, label="debug")        # With custom label
        """
        sep = kwargs.pop('sep', ' ')
        end = kwargs.pop('end', '\n')
        flush = kwargs.pop('flush', False)
        label = kwargs.pop('label', None)
        
        if not args:
            return
        
        output_lines = []
        
        # Single argument - try to detect variable name
        if len(args) == 1:
            arg = args[0]
            var_name = label or self._get_variable_name(depth=3)
            
            # Check for change
            if var_name:
                change_msg = self._detect_change(var_name, arg)
                if change_msg:
                    output_lines.append(change_msg)
                    self.output.write(end.join(output_lines) + end)
                    if flush:
                        self.output.flush()
                    return
            
            # Build normal output
            header = self._build_header(var_name, depth=3)
            output_lines.append(header)
            
            # Format the value
            formatted = self._format_value(arg)
            if var_name:
                output_lines.append(formatted)
            else:
                # No variable name detected, just show value
                if self.use_context:
                    output_lines.append(formatted)
                else:
                    output_lines = [formatted]
        
        else:
            # Multiple arguments
            header = self._build_header(depth=3)
            output_lines.append(header)
            
            for i, arg in enumerate(args, 1):
                formatted = self._format_value(arg)
                output_lines.append(f"  [{i}] {formatted}")
        
        # Write output
        output_text = '\n'.join(output_lines)
        self.output.write(output_text + end)
        
        if flush:
            self.output.flush()
    
    def trace(self, label: str = "TRACE") -> None:
        """
        Print the current call stack.
        
        Usage:
            gprint.trace()
            gprint.trace("checkpoint")
        """
        label = self._colorize(f"[{label}]", _ColorCodes.BRIGHT_RED)
        self.output.write(f"\n{label} Call Stack:\n")
        
        for i, frame_info in enumerate(inspect.stack()[1:], 1):
            filename = frame_info.filename.split('/')[-1]
            lineno = frame_info.lineno
            funcname = frame_info.function
            code = frame_info.code_context[0].strip() if frame_info.code_context else ""
            
            location = self._colorize(f"{filename}:{lineno}", _ColorCodes.BLUE)
            func = self._colorize(funcname, _ColorCodes.BRIGHT_YELLOW)
            
            self.output.write(f"  {i}. {location} in {func}\n")
            if code:
                self.output.write(f"     {code}\n")
        
        self.output.write('\n')
    
    def diff(self, obj1: Any, obj2: Any, label: str = "DIFF") -> None:
        """
        Show a deep difference between two objects.
        
        Usage:
            gprint.diff(old_dict, new_dict)
            gprint.diff(list1, list2, label="Changes")
        """
        label = self._colorize(f"[{label}]", _ColorCodes.BRIGHT_MAGENTA)
        self.output.write(f"\n{label}\n")
        
        if type(obj1) != type(obj2):
            self.output.write(f"  {self._colorize('Type mismatch:', _ColorCodes.BRIGHT_RED)}\n")
            self.output.write(f"    Left:  {type(obj1).__name__}\n")
            self.output.write(f"    Right: {type(obj2).__name__}\n")
            return
        
        if isinstance(obj1, dict) and isinstance(obj2, dict):
            self._diff_dicts(obj1, obj2)
        elif isinstance(obj1, (list, tuple)) and isinstance(obj2, (list, tuple)):
            self._diff_lists(obj1, obj2)
        else:
            if obj1 == obj2:
                self.output.write(f"  {self._colorize('No differences', _ColorCodes.BRIGHT_GREEN)}\n")
            else:
                self.output.write(f"  {self._colorize('Values differ:', _ColorCodes.BRIGHT_YELLOW)}\n")
                self.output.write(f"    Left:  {obj1}\n")
                self.output.write(f"    Right: {obj2}\n")
        
        self.output.write('\n')
    
    def _diff_dicts(self, dict1: dict, dict2: dict) -> None:
        """Helper to diff two dictionaries."""
        all_keys = set(dict1.keys()) | set(dict2.keys())
        
        if not all_keys:
            self.output.write(f"  {self._colorize('Both empty', _ColorCodes.BRIGHT_GREEN)}\n")
            return
        
        for key in sorted(all_keys):
            if key not in dict1:
                val = dict2[key]
                self.output.write(f"  {self._colorize('+', _ColorCodes.BRIGHT_GREEN)} {key}: {val}\n")
            elif key not in dict2:
                val = dict1[key]
                self.output.write(f"  {self._colorize('-', _ColorCodes.BRIGHT_RED)} {key}: {val}\n")
            elif dict1[key] != dict2[key]:
                self.output.write(f"  {self._colorize('~', _ColorCodes.BRIGHT_YELLOW)} {key}:\n")
                self.output.write(f"      {self._colorize('was:', _ColorCodes.RED)} {dict1[key]}\n")
                self.output.write(f"      {self._colorize('now:', _ColorCodes.GREEN)} {dict2[key]}\n")
    
    def _diff_lists(self, list1: list, list2: list) -> None:
        """Helper to diff two lists."""
        self.output.write(f"  Length: {len(list1)} → {len(list2)}\n")
        
        for i, (v1, v2) in enumerate(zip(list1, list2)):
            if v1 != v2:
                self.output.write(f"  Index [{i}]:\n")
                self.output.write(f"      {self._colorize('was:', _ColorCodes.RED)} {v1}\n")
                self.output.write(f"      {self._colorize('now:', _ColorCodes.GREEN)} {v2}\n")
        
        if len(list1) < len(list2):
            self.output.write(f"  {self._colorize('Added items:', _ColorCodes.BRIGHT_GREEN)}\n")
            for i, v in enumerate(list2[len(list1):], start=len(list1)):
                self.output.write(f"    [{i}] {v}\n")
        elif len(list1) > len(list2):
            self.output.write(f"  {self._colorize('Removed items:', _ColorCodes.BRIGHT_RED)}\n")
            for i, v in enumerate(list1[len(list2):], start=len(list2)):
                self.output.write(f"    [{i}] {v}\n")
    
    def timer(self, name: str = "timer", action: str = "start") -> Optional[float]:
        """
        Simple timer for measuring execution time.
        
        Usage:
            gprint.timer("block", "start")
            # ... code to measure ...
            elapsed = gprint.timer("block", "end")
        """
        action = action.lower()
        
        if action == "start":
            self._timers[name] = time.time()
            self.output.write(
                f"{self._colorize(f'⏱ Timer [{name}] started', _ColorCodes.BRIGHT_CYAN)}\n"
            )
            return None
        
        elif action == "end" or action == "stop":
            if name not in self._timers:
                self.output.write(
                    f"{self._colorize(f'⚠ Timer [{name}] not found', _ColorCodes.BRIGHT_YELLOW)}\n"
                )
                return None
            
            elapsed = time.time() - self._timers[name]
            
            # Format elapsed time
            if elapsed < 0.001:
                time_str = f"{elapsed * 1_000_000:.2f}µs"
            elif elapsed < 1:
                time_str = f"{elapsed * 1000:.2f}ms"
            else:
                time_str = f"{elapsed:.2f}s"
            
            self.output.write(
                f"{self._colorize(f'⏱ Timer [{name}]', _ColorCodes.BRIGHT_CYAN)}: {self._colorize(time_str, _ColorCodes.BRIGHT_GREEN)}\n"
            )
            
            del self._timers[name]
            return elapsed
        
        elif action == "lap":
            if name not in self._timers:
                self.output.write(
                    f"{self._colorize(f'⚠ Timer [{name}] not found', _ColorCodes.BRIGHT_YELLOW)}\n"
                )
                return None
            
            elapsed = time.time() - self._timers[name]
            
            # Format elapsed time
            if elapsed < 0.001:
                time_str = f"{elapsed * 1_000_000:.2f}µs"
            elif elapsed < 1:
                time_str = f"{elapsed * 1000:.2f}ms"
            else:
                time_str = f"{elapsed:.2f}s"
            
            self.output.write(
                f"{self._colorize(f'⏱ Timer [{name}] lap', _ColorCodes.BRIGHT_CYAN)}: {self._colorize(time_str, _ColorCodes.BRIGHT_GREEN)}\n"
            )
            
            return elapsed
    
    def clear_history(self) -> None:
        """Clear the change tracking history."""
        self._tracker.clear()
    
    def config(self, **kwargs) -> None:
        """
        Update configuration dynamically.
        
        Usage:
            gprint.config(use_color=False, track_changes=False)
        """
        for key, value in kwargs.items():
            if hasattr(self, key):
                setattr(self, key, value)


# Create a global instance
_default_gp = GuardPrint()


def gprint(*args, **kwargs):
    """Global smart print function. Use the default instance."""
    return _default_gp.gprint(*args, **kwargs)


def trace(label: str = "TRACE"):
    """Global trace function."""
    return _default_gp.trace(label)


def diff(obj1: Any, obj2: Any, label: str = "DIFF"):
    """Global diff function."""
    return _default_gp.diff(obj1, obj2, label)


def timer(name: str = "timer", action: str = "start") -> Optional[float]:
    """Global timer function."""
    return _default_gp.timer(name, action)


def config(**kwargs):
    """Configure the global instance."""
    return _default_gp.config(**kwargs)


def clear_history():
    """Clear history on the global instance."""
    return _default_gp.clear_history()


# Expose the class for advanced usage
__all__ = [
    'gprint',
    'trace',
    'diff',
    'timer',
    'config',
    'clear_history',
    'GuardPrint',
]
