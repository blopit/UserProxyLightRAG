const VERSION = '1';
const MAX_SRN_LENGTH = 255;
const WS32_REGEX = /^[a-f0-9]{32}$/;
const DNS_LABEL_REGEX = /^[a-z0-9_-]{1,63}$/;
const OPTIONAL_SCOPE_REGEX = /^(proj|thr|top)_[a-z0-9_-]{1,59}$/;
const VALID_SUBJECT_TYPES = new Set([
  'user',
  'agent',
  'workspace',
  'contact',
  'project',
  'system'
]);

export type SrnValidationResult = {
  valid: boolean;
  normalized?: string;
  error?: string;
};

const normalize = (value: string) => value.trim().toLowerCase();

const validateOptionalSegment = (
  segment: string,
  seen: Record<string, boolean>
): string | null => {
  if (!OPTIONAL_SCOPE_REGEX.test(segment)) {
    return 'srn.error.invalidOptionalScope';
  }

  const scopeType = segment.slice(0, 4); // "proj", "thr", "top_"
  if (seen[scopeType]) {
    return 'srn.error.duplicateOptionalScope';
  }
  seen[scopeType] = true;
  return null;
};

/**
 * Validate a complete SRN string. Returns normalized SRN and i18n key for errors.
 */
export const validateSrn = (srn: string): SrnValidationResult => {
  if (!srn) {
    return { valid: false, error: 'srn.error.required' };
  }

  const normalized = normalize(srn);

  if (normalized.length > MAX_SRN_LENGTH) {
    return { valid: false, error: 'srn.error.tooLong' };
  }

  const parts = normalized.split('.');
  if (parts.length < 4) {
    return { valid: false, error: 'srn.error.missingSegments' };
  }

  const [version, ws32, subjectType, subjectId, ...optional] = parts;

  if (version !== VERSION) {
    return { valid: false, error: 'srn.error.invalidVersion' };
  }

  if (!WS32_REGEX.test(ws32)) {
    return { valid: false, error: 'srn.error.invalidWorkspace' };
  }

  if (!VALID_SUBJECT_TYPES.has(subjectType)) {
    return { valid: false, error: 'srn.error.invalidSubjectType' };
  }

  if (!DNS_LABEL_REGEX.test(subjectId)) {
    return { valid: false, error: 'srn.error.invalidSubjectId' };
  }

  const seenScopes: Record<string, boolean> = {};
  for (const segment of optional) {
    const errorKey = validateOptionalSegment(segment, seenScopes);
    if (errorKey) {
      return { valid: false, error: errorKey };
    }
  }

  return { valid: true, normalized };
};

/**
 * Validate an SRN prefix string. Allows partial scopes for hierarchical filtering.
 */
export const validateSrnPrefix = (prefix: string): SrnValidationResult => {
  if (!prefix) {
    return { valid: false, error: 'srn.error.required' };
  }

  const normalized = normalize(prefix);

  if (normalized.length > MAX_SRN_LENGTH) {
    return { valid: false, error: 'srn.error.tooLong' };
  }

  const parts = normalized.split('.');
  if (parts.length < 2) {
    return { valid: false, error: 'srn.error.prefixTooShort' };
  }

  const [version, ws32, subjectType, subjectId, ...optional] = parts;

  if (version !== VERSION) {
    return { valid: false, error: 'srn.error.invalidVersion' };
  }

  if (!WS32_REGEX.test(ws32)) {
    return { valid: false, error: 'srn.error.invalidWorkspace' };
  }

  if (typeof subjectType !== 'undefined' && subjectType !== '') {
    if (!VALID_SUBJECT_TYPES.has(subjectType)) {
      return { valid: false, error: 'srn.error.invalidSubjectType' };
    }
  }

  if (typeof subjectId !== 'undefined' && subjectId !== '') {
    if (!DNS_LABEL_REGEX.test(subjectId)) {
      return { valid: false, error: 'srn.error.invalidSubjectId' };
    }
  }

  const seenScopes: Record<string, boolean> = {};
  for (const segment of optional) {
    const errorKey = validateOptionalSegment(segment, seenScopes);
    if (errorKey) {
      return { valid: false, error: errorKey };
    }
  }

  return { valid: true, normalized };
};

export const isEmptySrn = (value?: string | null): boolean => !value || value.trim() === '';

export const formatSrnShort = (srn?: string | null, fallback: string = '—'): string => {
  if (!srn) {
    return fallback;
  }
  const normalized = normalize(srn);
  const parts = normalized.split('.');
  if (parts.length < 4) {
    return normalized;
  }

  const ws32 = parts[1];
  const subjectType = parts[2];
  const subjectId = parts[3];
  const rest = parts.slice(4);
  const wsShort = ws32.slice(0, 6);
  const scopeSuffix = rest.length ? `.${rest.join('.')}` : '';
  return `${subjectType}.${subjectId}${scopeSuffix} (@${wsShort})`;
};

export const sanitizeSrnInput = (value: string): string => normalize(value);

export const clearIfSame = (value: string, other: string): string =>
  normalize(value) === normalize(other) ? '' : value;
