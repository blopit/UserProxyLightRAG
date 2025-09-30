# Task List - LightRAG SRN (Scope Resource Name) Implementation

## Overview
This document tracks all tasks for implementing SRN (Scope Resource Name) partitioning in LightRAG, enabling multi-tenant, multi-workspace, and multi-project data isolation within a single LightRAG instance.

---

## Phase 1: SRN Core Infrastructure

### SRN Utility Module
- [ ] Create `lightrag/srn.py` with SRN parsing and validation
- [ ] Implement SRN canonicalization and normalization
- [ ] Add SRN explosion into component fields
- [ ] Create error handling for malformed SRNs
- [ ] Add comprehensive SRN validation tests

### API Model Extensions
- [ ] Add `srn` and `srn_prefix` fields to `InsertTextRequest` in `document_routes.py`
- [ ] Add `srn` and `srn_prefix` fields to `QueryRequest` in `query_routes.py`
- [ ] Ensure backward compatibility with existing APIs
- [ ] Add SRN validation at API boundaries

---

## Phase 2: Data Flow Integration

### QueryParam Extensions
- [ ] Add `srn` and `srn_prefix` fields to `QueryParam` in `base.py`
- [ ] Maintain backward compatibility with default empty strings
- [ ] Update query parameter handling throughout the system

### Insert Pipeline Integration
- [ ] Thread SRN metadata through `ainsert()` operations in `lightrag.py`
- [ ] Stamp all chunks with SRN and exploded components
- [ ] Add SRN metadata to entity and relationship extraction
- [ ] Update document status with SRN context
- [ ] Ensure SRN propagation through all storage operations

### Storage Configuration
- [ ] Extend vector storage `meta_fields` to include SRN components
- [ ] Update `chunks_vdb` meta_fields: `{"full_doc_id","srn","ws32","subject_type","subject_id","proj","thr","top"}`
- [ ] Update `entities_vdb` meta_fields: `{"entity_name","srn","ws32","subject_type","subject_id","proj","thr","top"}`
- [ ] Update `relationships_vdb` meta_fields: `{"src_id","tgt_id","srn","ws32","subject_type","subject_id","proj","thr","top"}`

---

## Phase 3: Query Filtering Implementation

### Post-Filter Approach (Initial)
- [ ] Implement SRN-based result filtering after retrieval
- [ ] Add `_pass_scope()` helper function for filtering logic
- [ ] Filter chunks, entities, and relationships by SRN
- [ ] Ensure backward compatibility with existing queries
- [ ] Add comprehensive filtering tests

### Pushdown Filtering (Optimized)
- [ ] Add `metadata_filter` parameter to vector storage query interfaces
- [ ] Implement PostgreSQL pushdown filtering with SRN columns
- [ ] Add Qdrant payload filtering for SRN matching
- [ ] Implement Milvus boolean expressions for SRN filtering
- [ ] Add Chroma/Mongo/Faiss metadata filtering
- [ ] Create performance benchmarks for filtering approaches

---

## Phase 4: Graph Storage Integration

### Neo4j/AGE Integration
- [ ] Add SRN properties to graph nodes and edges
- [ ] Extend graph queries with SRN filters
- [ ] Implement SRN-based subgraph isolation
- [ ] Update graph visualization to respect SRN scopes
- [ ] Add graph-level SRN filtering tests

### Graph Query Extensions
- [ ] Filter knowledge graph retrieval by SRN
- [ ] Support SRN prefix matching for hierarchical scopes
- [ ] Update graph traversal operations with SRN context
- [ ] Ensure graph operations maintain SRN isolation

---

## Phase 5: Database Schema & Migration

### Schema Updates
- [ ] Create migration scripts for SRN columns
- [ ] Add SRN columns to vector tables (chunks, entities, relationships)
- [ ] Add SRN columns to KV tables (text_chunks, full_docs, doc_status)
- [ ] Create indexes for efficient SRN-based queries
- [ ] Add composite indexes for hierarchical SRN queries

### Migration Scripts
- [ ] Create `migrations/add_srn_columns.sql` for schema updates
- [ ] Write `scripts/backfill_srn.py` for existing data migration
- [ ] Implement batch migration with progress tracking
- [ ] Add rollback capabilities for failed migrations
- [ ] Create migration validation tests

---

## Phase 6: Testing & Validation

### Unit Tests
- [ ] Test SRN parsing and validation edge cases
- [ ] Test SRN canonicalization and normalization
- [ ] Test SRN explosion and component extraction
- [ ] Test error handling for malformed SRNs
- [ ] Test backward compatibility with existing operations

### Integration Tests
- [ ] Test end-to-end SRN isolation between different scopes
- [ ] Test cross-scope data leakage prevention
- [ ] Test SRN-based filtering in all storage backends
- [ ] Test graph operations with SRN isolation
- [ ] Test API endpoints with SRN parameters

### E2E Tests
- [ ] Test multi-tenant scenarios with different SRNs
- [ ] Test complex SRN hierarchies (proj/thr/top combinations)
- [ ] Test migration of existing data to SRN format
- [ ] Test performance under load with multiple SRNs
- [ ] Test security isolation between tenants

---

## Phase 7: Documentation & Examples

### API Documentation
- [ ] Document SRN format and usage patterns
- [ ] Add SRN examples to API documentation
- [ ] Create client integration examples
- [ ] Document migration procedures
- [ ] Add troubleshooting guide for SRN issues

### Code Documentation
- [ ] Add comprehensive docstrings to SRN utilities
- [ ] Document SRN integration points in core classes
- [ ] Add inline comments for SRN filtering logic
- [ ] Document performance considerations
- [ ] Add architectural decision records for SRN design

---

## Phase 8: Performance & Security

### Performance Optimization
- [ ] Benchmark SRN filtering performance
- [ ] Optimize database indexes for SRN queries
- [ ] Implement query result caching for SRN scopes
- [ ] Add performance monitoring for SRN operations
- [ ] Optimize batch operations for SRN assignments

### Security & Access Control
- [ ] Implement SRN validation at API boundaries
- [ ] Add tenant-based SRN derivation from API keys
- [ ] Prevent cross-tenant data access
- [ ] Add audit trails for SRN-based operations
- [ ] Implement rate limiting per SRN scope

---

## Phase 9: Production Readiness

### Monitoring & Observability
- [ ] Add metrics for SRN operations
- [ ] Implement alerting for SRN-related issues
- [ ] Add logging for SRN-based operations
- [ ] Create dashboards for SRN usage patterns
- [ ] Monitor cross-scope data leakage

### Deployment & Operations
- [ ] Create deployment guides for SRN-enabled LightRAG
- [ ] Add configuration options for SRN enforcement
- [ ] Create operational runbooks for SRN issues
- [ ] Add health checks for SRN functionality
- [ ] Create backup and recovery procedures for SRN data

---

## Success Criteria

### Functional Requirements
- [ ] Complete data isolation between different SRN scopes
- [ ] Zero cross-contamination in queries across SRN boundaries
- [ ] Successful migration of existing data to SRN format
- [ ] Backward compatibility with existing LightRAG operations
- [ ] Support for complex SRN hierarchies (proj/thr/top combinations)

### Performance Requirements
- [ ] <10% query latency increase with SRN filtering
- [ ] Efficient index utilization for SRN-based queries
- [ ] Scalable to thousands of concurrent SRN scopes
- [ ] Fast SRN validation and parsing (<1ms per operation)
- [ ] Efficient memory usage for SRN metadata

### Security Requirements
- [ ] Complete tenant isolation with no data leakage
- [ ] Secure SRN validation and access control
- [ ] Audit trails for all SRN-based operations
- [ ] Protection against SRN-based attacks
- [ ] Compliance with data privacy requirements

---

## Project Status

🚧 **SRN Implementation in Progress**
- Core infrastructure: Planning phase
- Data flow integration: Not started
- Query filtering: Not started
- Graph storage: Not started
- Database migration: Not started
- Testing: Not started

**Next Steps**: Begin with SRN utility module creation and API model extensions.