```mermaid
flowchart LR
Server
Handler
Service
DAO

Server --> Handler
Handler --> Service
Service --> DAO
```
