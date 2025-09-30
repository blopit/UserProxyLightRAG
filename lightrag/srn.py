"""SRN (Scope Resource Name) utility module for LightRAG.

This module provides utilities for parsing, validating, and manipulating
Scope Resource Names (SRNs) that enable multi-tenant, multi-workspace,
and multi-project data isolation within LightRAG.

SRN Format:
    1.<ws32>.<subject_type>.<subject_id>[.proj_<project>][.thr_<thread>][.top_<topic>]

Components:
    - Version: Always "1" (for future compatibility)
    - ws32: 32-character hex workspace identifier
    - subject_type: Union[user, agent, workspace, contact, project, system](extensible)
    - subject_id: Unique identifier within subject type
    - Optional scopes: proj_, thr_, top_ for project, thread, and topic isolation

Constraints:
    - DNS-style labels: [a-z0-9_-]{1,63} per segment
    - Total length ≤ 255 characters
    - Unicode normalization: NFC
    - Case-insensitive (stored lowercase)
"""

import re
import unicodedata
from dataclasses import dataclass
from typing import Optional, Dict, Any


class SRNValidationError(ValueError):
    """Raised when SRN validation fails."""
    pass


class SRNParseError(SRNValidationError):
    """Raised when SRN parsing fails."""
    pass


@dataclass
class SRN:
    """Represents a parsed and validated SRN."""

    version: str
    ws32: str
    subject_type: str
    subject_id: str
    project: Optional[str] = None
    thread: Optional[str] = None
    topic: Optional[str] = None

    def __str__(self) -> str:
        """Convert SRN back to string representation."""
        parts = [self.version, self.ws32, self.subject_type, self.subject_id]

        if self.project:
            parts.append(f"proj_{self.project}")
        if self.thread:
            parts.append(f"thr_{self.thread}")
        if self.topic:
            parts.append(f"top_{self.topic}")

        return ".".join(parts)

    def __eq__(self, other) -> bool:
        """Check equality with another SRN."""
        if not isinstance(other, SRN):
            return False
        return (
            self.version == other.version and
            self.ws32 == other.ws32 and
            self.subject_type == other.subject_type and
            self.subject_id == other.subject_id and
            self.project == other.project and
            self.thread == other.thread and
            self.topic == other.topic
        )


# Validation patterns
VERSION_PATTERN = re.compile(r"^1$")
WS32_PATTERN = re.compile(r"^[a-f0-9]{32}$")
SUBJECT_TYPE_PATTERN = re.compile(r"^(Union[user, agent, workspace, contact, project, system])$")
DNS_LABEL_PATTERN = re.compile(r"^[a-z0-9_-]{1,63}$")
OPTIONAL_SCOPE_PATTERN = re.compile(r"^(Union[proj, thr, top])_[a-z0-9_-]{1,59}$")

# Valid subject types
VALID_SUBJECT_TYPES = {"user", "agent", "workspace", "contact", "project", "system"}

# Maximum SRN length
MAX_SRN_LENGTH = 255


def validate_srn(srn_str: str, raise_on_invalid: bool = False) -> bool:
    """Validate an SRN string format.

    Args:
        srn_str: SRN string to validate
        raise_on_invalid: If True, raise SRNValidationError on invalid SRN

    Returns:
        True if valid, False if invalid

    Raises:
        SRNValidationError: If raise_on_invalid=True and SRN is invalid
    """
    try:
        # Basic checks
        if not srn_str or not isinstance(srn_str, str):
            if raise_on_invalid:
                raise SRNValidationError("SRN must be a non-empty string")
            return False

        # Length check
        if len(srn_str) > MAX_SRN_LENGTH:
            if raise_on_invalid:
                raise SRNValidationError(f"SRN length exceeds {MAX_SRN_LENGTH} characters")
            return False

        # Split into components
        parts = srn_str.split(".")
        if len(parts) < 4:
            if raise_on_invalid:
                raise SRNValidationError("SRN must have at least 4 components")
            return False

        # Validate version
        version = parts[0]
        if not VERSION_PATTERN.match(version):
            if raise_on_invalid:
                raise SRNValidationError(f"Invalid version: {version}")
            return False

        # Validate ws32
        ws32 = parts[1]
        if not WS32_PATTERN.match(ws32):
            if raise_on_invalid:
                raise SRNValidationError(f"Invalid workspace ID: {ws32}")
            return False

        # Validate subject_type
        subject_type = parts[2]
        if not SUBJECT_TYPE_PATTERN.match(subject_type):
            if raise_on_invalid:
                raise SRNValidationError(f"Invalid subject type: {subject_type}")
            return False

        # Validate subject_id
        subject_id = parts[3]
        if not DNS_LABEL_PATTERN.match(subject_id):
            if raise_on_invalid:
                raise SRNValidationError(f"Invalid subject ID: {subject_id}")
            return False

        # Validate optional scopes
        for part in parts[4:]:
            if not OPTIONAL_SCOPE_PATTERN.match(part):
                if raise_on_invalid:
                    raise SRNValidationError(f"Invalid optional scope: {part}")
                return False

        return True

    except Exception as e:
        if raise_on_invalid:
            if isinstance(e, SRNValidationError):
                raise
            raise SRNValidationError(f"SRN validation failed: {str(e)}")
        return False


def canonicalize_srn(srn_str: str) -> str:
    """Canonicalize an SRN string.

    Performs case normalization (to lowercase) and Unicode NFC normalization.

    Args:
        srn_str: SRN string to canonicalize

    Returns:
        Canonicalized SRN string

    Raises:
        SRNValidationError: If SRN format is invalid
    """
    # Convert to lowercase first
    srn_lower = srn_str.lower()

    # Unicode NFC normalization
    srn_normalized = unicodedata.normalize('NFC', srn_lower)

    # Validate the normalized form
    if not validate_srn(srn_normalized):
        raise SRNValidationError(f"Cannot canonicalize invalid SRN: {srn_str}")

    return srn_normalized


def parse_srn(srn_str: str) -> SRN:
    """Parse an SRN string into an SRN object.

    Args:
        srn_str: SRN string to parse

    Returns:
        Parsed SRN object

    Raises:
        SRNParseError: If SRN cannot be parsed
    """
    try:
        # Canonicalize first
        canonical_srn = canonicalize_srn(srn_str)

        # Split into parts
        parts = canonical_srn.split(".")

        if len(parts) < 4:
            raise SRNParseError(f"SRN must have at least 4 components, got {len(parts)}")

        # Extract basic components
        version = parts[0]
        ws32 = parts[1]
        subject_type = parts[2]
        subject_id = parts[3]

        # Validate basic components
        if not VERSION_PATTERN.match(version):
            raise SRNParseError(f"Invalid version: {version}")
        if not WS32_PATTERN.match(ws32):
            raise SRNParseError(f"Invalid workspace ID: {ws32}")
        if not SUBJECT_TYPE_PATTERN.match(subject_type):
            raise SRNParseError(f"Invalid subject type: {subject_type}")
        if not DNS_LABEL_PATTERN.match(subject_id):
            raise SRNParseError(f"Invalid subject ID: {subject_id}")

        # Parse optional scopes
        project = None
        thread = None
        topic = None

        for part in parts[4:]:
            if part.startswith("proj_"):
                if project is not None:
                    raise SRNParseError(f"Duplicate project scope: {part}")
                project = part[5:]  # Remove "proj_" prefix
                if not DNS_LABEL_PATTERN.match(part):
                    raise SRNParseError(f"Invalid project scope format: {part}")
            elif part.startswith("thr_"):
                if thread is not None:
                    raise SRNParseError(f"Duplicate thread scope: {part}")
                thread = part[4:]  # Remove "thr_" prefix
                if not DNS_LABEL_PATTERN.match(part):
                    raise SRNParseError(f"Invalid thread scope format: {part}")
            elif part.startswith("top_"):
                if topic is not None:
                    raise SRNParseError(f"Duplicate topic scope: {part}")
                topic = part[4:]  # Remove "top_" prefix
                if not DNS_LABEL_PATTERN.match(part):
                    raise SRNParseError(f"Invalid topic scope format: {part}")
            else:
                raise SRNParseError(f"Invalid optional scope format: {part}")

        return SRN(
            version=version,
            ws32=ws32,
            subject_type=subject_type,
            subject_id=subject_id,
            project=project,
            thread=thread,
            topic=topic,
        )

    except SRNValidationError:
        # Re-raise validation errors as parse errors
        raise SRNParseError(f"Failed to parse SRN: {srn_str}")
    except Exception as e:
        raise SRNParseError(f"Failed to parse SRN '{srn_str}': {str(e)}")


def explode_srn_components(srn_str: str) -> Dict[str, Any]:
    """Explode an SRN into its component fields.

    Args:
        srn_str: SRN string to explode

    Returns:
        Dictionary with SRN component fields

    Raises:
        SRNParseError: If SRN cannot be parsed
    """
    srn = parse_srn(srn_str)

    return {
        "version": srn.version,
        "ws32": srn.ws32,
        "subject_type": srn.subject_type,
        "subject_id": srn.subject_id,
        "project": srn.project,
        "thread": srn.thread,
        "topic": srn.topic,
    }


def match_srn_prefix(srn_str: str, prefix: str) -> bool:
    """Check if an SRN matches a given prefix.

    Supports hierarchical prefix matching:
    - Empty prefix matches everything
    - Workspace-level: "1.abc123..."
    - Subject-level: "1.abc123....user.test123"
    - Project-level: "1.abc123....user.test123.proj_webapp"

    Args:
        srn_str: Full SRN to check
        prefix: SRN prefix to match against

    Returns:
        True if SRN matches prefix, False otherwise
    """
    # Empty prefix matches everything
    if not prefix:
        return True

    # Canonicalize the full SRN
    try:
        canonical_srn = canonicalize_srn(srn_str)
    except SRNValidationError:
        # If SRN is invalid, no match
        return False

    # For prefix, just normalize case and unicode, don't validate fully
    # since it might be a partial SRN
    canonical_prefix = unicodedata.normalize('NFC', prefix.lower())

    # Split into components
    srn_parts = canonical_srn.split(".")
    prefix_parts = canonical_prefix.split(".")

    # Prefix cannot be longer than SRN
    if len(prefix_parts) > len(srn_parts):
        return False

    # Check each component for exact match
    for i, prefix_part in enumerate(prefix_parts):
        if srn_parts[i] != prefix_part:
            return False

    return True