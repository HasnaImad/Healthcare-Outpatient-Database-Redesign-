# Healthcare Outpatient Database Redesign

## Project Overview

The Healthcare Outpatient Database Redesign project focuses on designing and optimizing a relational database for managing healthcare outpatient information.

The project involves creating a structured database, generating a large dataset, and evaluating database performance through different indexing techniques. The main goal is to improve query execution efficiency and understand how database indexes affect performance when working with large amounts of data.

## Project Objectives

- Design a relational database for healthcare outpatient operations.
- Organize healthcare data using relational tables and relationships.
- Generate a large dataset for database testing.
- Analyze query performance using different indexing techniques.
- Compare query execution times before and after index implementation.

## Database Design

The database consists of 19 relational tables designed to represent different aspects of healthcare outpatient operations.

The project includes more than 21 million generated records in the full dataset.

## Performance Measurement and Optimization

My assigned part of the project focused on database performance measurement and indexing analysis.

The following techniques were used:

- **Full Table Scan:** Used as a baseline to evaluate query performance without additional indexes.
- **B-tree Indexing:** Applied to individual columns to improve data retrieval.
- **Composite Indexing:** Applied to multiple columns to optimize queries involving more than one condition.
- **EXPLAIN:** Used to examine query execution plans.
- **EXPLAIN ANALYZE:** Used to analyze actual query execution performance.

### Performance Results

The following results were measured using a 60,000-row test dataset:

| Query | Before Indexing | After Indexing |
|---|---:|---:|
| Patient ID Search | 29.6 ms | 0.095 ms |
| Date Range Search | 188 ms | 4.67 ms |
| Doctor and Date Search | 34.4 ms | 0.0845 ms |

These results demonstrate how appropriate indexing can significantly reduce query execution time.

## Technologies and Tools

- **Database Management System:** MySQL
- **Query Language:** SQL
- **Indexing:** B-tree Indexes, Composite Indexes
- **Performance Analysis:** EXPLAIN, EXPLAIN ANALYZE
- **Data Generation:** Python

## Project Type

University Project – Advanced Database Systems

## Learning Outcomes

- Developed practical experience in relational database design.
- Improved understanding of database indexing techniques.
- Learned how to analyze query execution plans.
- Gained experience in measuring and comparing database performance.
- Understood the importance of query optimization when working with large datasets.
