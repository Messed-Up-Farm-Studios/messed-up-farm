```mermaid
flowchart TB
Bootstrap
SplashScreen
LoadingScreen
MainMenu
Credits
Play


Bootstrap --> SplashScreen
SplashScreen --> LoadingScreen
LoadingScreen --> MainMenu

MainMenu --> Credits
MainMenu --> Play

Credits --> MainMenu
```
