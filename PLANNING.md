# LightRAG SRN (Scope Resource Name) Implementation Plan

## Project Overview
This document outlines the implementation plan for adding SRN (Scope Resource Name) partitioning to LightRAG, enabling multi-tenant, multi-workspace, and multi-project data isolation within a single LightRAG instance.

## Architecture Context

### Current LightRAG Structure
- **API Layer**: FastAPI routes in `lightrag/api/routers/`
  - `document_routes.py`: File/text ingestion and pipeline indexing
  - `query_routes.py`: Query processing with `QueryRequest` → `QueryParam` → `rag.aquery()`
- **Core Engine**: `lightrag/lightrag.py` handles the main RAG operations
- **Storage Layer**: Four storage families (KV, VECTOR, GRAPH, DOC_STATUS) with multiple backends
- **Query Configuration**: `QueryParam` in `base.py` defines search parameters and modes

### Data Flow
```
API Request → LightRAG.ainsert → {KV, VECTOR, GRAPH} → Doc Status
Query Request → QueryParam → Vector/Graph Retrieval → Response
```

## SRN Design

### Format Specification
```
1.<ws32>.<subject_type>.<subject_id>[.proj_<project>][.thr_<thread>][.top_<topic>]
```

### Components
- **Version**: Always `1` (for future compatibility)
- **ws32**: 32-character hex workspace identifier
- **subject_type**: `user|agent|workspace|contact|project|system` (extensible)
- **subject_id**: Unique identifier within subject type
- **Optional scopes**: `proj_`, `thr_`, `top_` for project, thread, and topic isolation

### Constraints
- DNS-style labels: `[a-z0-9_-]{1,63}` per segment
- Total length ≤ 255 characters
- Unicode normalization: NFC
- Case-insensitive (stored lowercase)

## Implementation Strategy

### Phase 1: Core SRN Infrastructure
1. **SRN Utility Module** (`lightrag/srn.py`)
   - Parse and validate SRN strings
   - Canonicalization and normalization
   - Explode SRN into component fields
   - Error handling for malformed SRNs

2. **API Model Extensions**
   - Add `srn` and `srn_prefix` fields to request models
   - Backward compatibility with existing APIs
   - Optional scope parameters

### Phase 2: Data Flow Integration
1. **Insert Pipeline**
   - Thread SRN metadata through `ainsert()` operations
   - Stamp all chunks, entities, and relations with SRN
   - Update document status with SRN context

2. **Storage Configuration**
   - Extend vector storage `meta_fields` to include SRN components
   - Add SRN columns to database schemas
   - Create indexes for efficient SRN-based queries

### Phase 3: Query Filtering
1. **Post-Filter Approach** (Initial)
   - Filter results after retrieval in Python
   - Minimal changes to storage interfaces
   - Backward compatible

2. **Pushdown Filtering** (Optimized)
   - Add metadata filters to storage query interfaces
   - Backend-specific optimizations (PostgreSQL, Qdrant, Milvus, etc.)
   - Index-based filtering for performance

### Phase 4: Graph Storage
1. **Neo4j/AGE Integration**
   - Add SRN properties to nodes and edges
   - Extend graph queries with SRN filters
   - Maintain graph isolation per scope

2. **Graph Query Extensions**
   - Filter knowledge graph retrieval by SRN
   - Support SRN prefix matching for hierarchical scopes

## File Modifications

### New Files
- `lightrag/srn.py`: SRN parsing and validation utilities
- `scripts/backfill_srn.py`: Migration script for existing data
- `migrations/add_srn_columns.sql`: Database schema updates

### Modified Files
- `lightrag/base.py`: Add SRN fields to `QueryParam`
- `lightrag/lightrag.py`: Thread SRN through insert/query operations
- `lightrag/api/routers/document_routes.py`: Accept SRN in insert requests
- `lightrag/api/routers/query_routes.py`: Accept SRN filtering in queries
- Storage implementations: Add SRN metadata support

## Performance Considerations

### Indexing Strategy
- Primary index on `srn` for exact matches
- Composite index on `(ws32, subject_type, subject_id)` for hierarchical queries
- Prefix indexes for SRN prefix matching

### Query Optimization
- Post-filter for quick implementation
- Pushdown filtering for production performance
- Batch operations for bulk SRN assignments

## Security & Isolation

### Access Control
- Validate SRN at API boundaries
- Tenant-based SRN derivation from API keys
- Prevent cross-tenant data access

### Data Isolation
- Complete separation of data by SRN
- No cross-contamination between scopes
- Audit trails for SRN-based operations

## Migration Strategy

### Existing Data
- Assign default SRNs based on workspace configuration
- Batch migration with progress tracking
- Rollback capabilities for failed migrations

### Backward Compatibility
- Default empty SRN for existing operations
- Gradual migration of client applications
- Feature flags for SRN enforcement

## Testing Strategy

### Unit Tests
- SRN parsing and validation
- Edge cases and error conditions
- Round-trip serialization

### Integration Tests
- End-to-end SRN isolation
- Cross-scope data leakage prevention
- Performance under load

### E2E Tests
- Multi-tenant scenarios
- Complex SRN hierarchies
- Migration validation

## Success Metrics

### Functional
- Complete data isolation between SRNs
- Zero cross-contamination in queries
- Successful migration of existing data

### Performance
- <10% query latency increase
- Efficient index utilization
- Scalable to thousands of SRNs

### Operational
- Clear error messages for SRN issues
- Monitoring and alerting for SRN operations
- Documentation for client integration
