# Snowflake SQL Organization

Run scripts in numeric order.

Folders:
- `00_setup`: database, schema, storage integration, stage setup
- `10_bronze`: raw table loads and change streams
- `20_silver`: transformed tables and merge procedures/tasks
- `30_gold`: final reporting schema and views
- `90_validation`: manual checks and task execution scripts

Suggested execution flow:
1. Run `00_setup`
2. Run `10_bronze`
3. Run `20_silver`
4. Run `30_gold`
5. Use `90_validation` for manual verification

