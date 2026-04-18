# Contributing to LLM Orchestration Layer

Thank you for your interest in contributing! We welcome contributions from the community.

## Code of Conduct

Be respectful and inclusive. We are committed to providing a welcoming and inspiring community.

## How to Contribute

### Reporting Bugs

- Check if the bug has already been reported
- Include Python version, OS, and relevant environment info
- Provide a minimal example that reproduces the issue
- Describe the expected and actual behavior

### Suggesting Enhancements

- Check if the enhancement has been suggested
- Explain the use case and benefits
- Provide examples of how it would work

### Pull Requests

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/amazing-feature`
3. Make your changes
4. Add tests for new functionality
5. Run tests and linting: `make test lint`
6. Commit with clear messages: `git commit -m 'Add amazing feature'`
7. Push to your branch: `git push origin feature/amazing-feature`
8. Open a pull request

## Development Setup

```bash
# Install development dependencies
make install-dev

# Run tests
make test

# Run linting
make lint

# Format code
make format
```

## Coding Standards

- Follow PEP 8 style guide
- Use type hints
- Add docstrings to functions and classes
- Keep functions focused and concise

### Example Function

```python
"""
Example well-structured function
"""
from typing import List, Dict, Any

def process_responses(responses: List[Dict[str, Any]]) -> str:
    """
    Process responses from multiple models.
    
    Args:
        responses: List of response dictionaries
        
    Returns:
        Processed response string
    """
    if not responses:
        raise ValueError("No responses provided")
    
    return responses[0].get("content", "")
```

## Testing Guidelines

- Write tests for all new features
- Aim for >80% code coverage
- Use descriptive test names
- Mock external dependencies

```python
def test_feature_name():
    """Test description"""
    # Arrange
    input_data = "test"
    
    # Act
    result = function(input_data)
    
    # Assert
    assert result == "expected"
```

## Documentation

- Update README.md for user-facing changes
- Add docstrings to public APIs
- Include examples for new features
- Update DEVELOPMENT.md for developer docs

## Commit Messages

Use clear, descriptive commit messages:

```
Type: Brief description

Longer explanation if needed. Can include:
- Why this change was made
- How it addresses the issue
- Any related issues

Fixes #123
```

**Types:**
- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation changes
- `style`: Code style changes
- `refactor`: Code refactoring
- `test`: Test additions/changes
- `chore`: Build process, dependencies

## Review Process

1. Maintainers review the PR
2. Changes may be requested
3. Update your PR based on feedback
4. PR is merged when approved

## Release Process

- Maintainers handle versioning and releases
- Follows semantic versioning
- Updated changelog with each release

## Questions?

- Open an issue for discussion
- Email: support@example.com
- Discord: [Community Link]

## License

By contributing, you agree that your contributions will be licensed under the MIT License.

Thank you for contributing! 🎉
