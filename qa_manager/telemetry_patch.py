"""
Monkey patch for google-adk telemetry to handle bytes serialization.

This patches the telemetry.trace_call_llm function to properly serialize
bytes objects that may appear in LLM responses, including thought_signature fields.
"""

import json
from typing import Any
import base64
import sys

# Store original function
_original_json_dumps = json.dumps


def _clean_bytes_in_obj(obj: Any) -> Any:
    """Recursively clean bytes objects from nested structures."""
    if isinstance(obj, bytes):
        # Convert bytes to base64 string for serialization
        return base64.b64encode(obj).decode('utf-8')
    elif isinstance(obj, dict):
        return {k: _clean_bytes_in_obj(v) for k, v in obj.items()}
    elif isinstance(obj, (list, tuple)):
        return [_clean_bytes_in_obj(item) for item in obj]
    else:
        return obj


def _json_encoder_with_bytes(obj: Any) -> Any:
    """Custom JSON encoder that handles bytes objects."""
    if isinstance(obj, bytes):
        # Convert bytes to base64 string for serialization
        return base64.b64encode(obj).decode('utf-8')
    raise TypeError(f'Object of type {type(obj).__name__} is not JSON serializable')


def _patched_json_dumps(obj: Any, *args, **kwargs) -> str:
    """Patched json.dumps that handles bytes in nested structures."""
    # Pre-process object to clean bytes before serialization
    cleaned_obj = _clean_bytes_in_obj(obj)
    
    # Set default handler if not already provided
    if 'default' not in kwargs:
        kwargs['default'] = _json_encoder_with_bytes
    
    return _original_json_dumps(cleaned_obj, *args, **kwargs)


def apply_telemetry_patch() -> None:
    """Apply the telemetry patch to google.adk."""
    try:
        # Patch at the json module level globally
        import json as json_module
        json_module.dumps = _patched_json_dumps
        
        # Try to patch at multiple levels to ensure coverage
        try:
            import google.adk.telemetry
            google.adk.telemetry.json.dumps = _patched_json_dumps
        except (ImportError, AttributeError):
            pass
        
        # Also try to patch the telemetry submodule if it exists
        try:
            from google.adk import telemetry
            if hasattr(telemetry, 'json'):
                telemetry.json.dumps = _patched_json_dumps
        except (ImportError, AttributeError):
            pass
        
        sys.stderr.write("[PATCH] Applied telemetry bytes serialization patch to google.adk\n")
        sys.stderr.flush()
    except Exception as e:
        sys.stderr.write(f"[PATCH WARNING] Could not apply telemetry patch: {e}\n")
        sys.stderr.flush()


__all__ = ['apply_telemetry_patch']

