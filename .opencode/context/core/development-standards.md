# Development Standards

## Code Quality Standards for InsightCR

### Python Conventions
- **Follow PEP 8** style guide
- **Maximum line length**: 100 characters
- **Indentation**: 4 spaces (no tabs)
- **Naming**:
  - Functions: `snake_case` (e.g., `get_connection`)
  - Classes: `PascalCase` (e.g., `DataProcessor`)
  - Constants: `UPPER_SNAKE_CASE` (e.g., `MAX_RETRY_COUNT`)
  - Private methods: `_leading_underscore`

### Type Hints
All function parameters and return values MUST have type hints:
```python
def process_data(df: pd.DataFrame, config: dict) -> dict:
    """Process dataframe with configuration.
    
    Args:
        df: Input DataFrame to process.
        config: Configuration dictionary.
    
    Returns:
        Dictionary with processing results.
    """
    pass
```

### Docstrings
Use **Google-style** docstrings for all public functions:
```python
def function_name(param1: Type1, param2: Type2) -> ReturnType:
    """Short one-line description.
    
    Longer description if needed.
    
    Args:
        param1: Description of param1.
        param2: Description of param2.
    
    Returns:
        Description of return value.
    
    Raises:
        ValueError: When condition causes error.
    """
```

### Inline Comments
Add comments every 5-10 lines for complex logic:
- Explain WHY (not WHAT)
- Keep comments updated with code changes
- Use full sentences for clarity

### Prohibited Patterns
- ❌ `TODO` comments in production code
- ❌ Placeholder implementations
- ❌ Hardcoded secrets/credentials
- ❌ Missing error handling
- ❌ Fragmented/incomplete functions

### Required Imports
Standard library first, then third-party, then local:
```python
import os
import re
from datetime import datetime

import pandas as pd
import numpy as np
import sqlite3

from . import local_module
```

### File Headers
All Python files should have:
```python
#!/usr/bin/env python3
"""
ModuleName - Brief description.

Longer description if needed.
"""
```

### Testing Requirements
- Test all public functions
- Minimum 80% code coverage
- Descriptive test names: `test_<function>_<scenario>`
