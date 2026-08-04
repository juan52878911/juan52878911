<!-- Banner 100% pixel: ni un <text>, ni una font-family, ni un <script>.
     Generado por assets/src/gen.py — ver assets/README-hosting.md -->
<p align="center">
  <img src="assets/banner.svg" alt="ASCCI — Juan Pablo Bedoya, Senior Backend &amp; AI Systems Engineer" width="100%"/>
</p>

<p align="center">
  <a href="https://asccilabs.com"><img src="https://img.shields.io/badge/asccilabs.com-00CD00?style=flat-square&labelColor=0a0e0a&logoColor=00cd00" alt="Sitio"/></a>
  <a href="https://radar.asccilabs.com"><img src="https://img.shields.io/badge/radar-00CDCD?style=flat-square&labelColor=0a0e0a" alt="AWS Radar"/></a>
  <a href="https://www.linkedin.com/in/juan-pablo-bedoya-benavides-2a111a191/"><img src="https://img.shields.io/badge/linkedin-E5E510?style=flat-square&labelColor=0a0e0a" alt="LinkedIn"/></a>
  <a href="mailto:juanbedoya843@gmail.com"><img src="https://img.shields.io/badge/mail-BC3FBC?style=flat-square&labelColor=0a0e0a" alt="Email"/></a>
</p>

```
┌─────────────────────────────────────────────────────────────────────────┐
│ ASCCI@LABS:~$ whoami                                                    │
└─────────────────────────────────────────────────────────────────────────┘
```

Backend e infraestructura de sistemas de IA. Me interesa lo que corre **sobre metal
propio**: RAG e inferencia privada, tuberías de datos que no dependen de la API de
nadie, y la plomería que las mantiene vivas — túneles, reverse proxies, systemd, y
presupuestos de recursos medidos en MB, no en dólares de factura.

```
  ♦  Co-founder de Ascci Labs .................. asccilabs.com
  ♣  AWS Radar · dedup semántico + traducción .. radar.asccilabs.com
  ♠  Aura CRM · workflows visuales ............. en construcción
  ☼  Abierto a contratos remotos en USD
  ►  Bogotá, Colombia
```

```
┌─────────────────────────────────────────────────────────────────────────┐
│ ASCCI@LABS:~$ ls -la stack/                                             │
└─────────────────────────────────────────────────────────────────────────┘
```

| | |
|---|---|
| `♦ LENGUAJES` | Java · Python · Rust · Node |
| `♣ SERVICIOS` | gRPC · Fastify · Spring |
| `☼ IA LOCAL`  | Transformers.js · Marian MT · Ollama · Qiskit |
| `♠ DATOS`     | SQLite + sqlite-vec + FTS5 · PostgreSQL |
| `► INFRA`     | Proxmox · K3s · Caddy · WireGuard · systemd · Linux |

```
┌─────────────────────────────────────────────────────────────────────────┐
│ ASCCI@LABS:~$ traceroute asccilabs.com                                  │
└─────────────────────────────────────────────────────────────────────────┘
```

Todo lo publicado corre en hardware mío, detrás de CGNAT, expuesto por un borde en la nube:

```mermaid
flowchart LR
    U([INTERNET]) -->|HTTPS| C

    subgraph OCI["ORACLE CLOUD · ARM64 free tier"]
        C["CADDY<br/>auto-TLS"] --> N["NEXT.JS<br/>:3000"]
    end

    C -.->|WIREGUARD| CT

    subgraph HOME["CASA · PROXMOX"]
        CT["LXC app-noticias<br/>Fastify + SQLite :8080"] --> AI["MODELOS LOCALES<br/>embeddings · traduccion"]
    end

    style OCI fill:#0a1a0a,stroke:#00cd00,color:#23d18b
    style HOME fill:#0a1a1a,stroke:#00cdcd,color:#00cdcd
    style C fill:#00cd00,stroke:#23d18b,color:#0a0e0a
    style CT fill:#00cdcd,stroke:#00cdcd,color:#0a0e0a
    style U fill:#0a0e0a,stroke:#54665a,color:#e5e5e5
    style N fill:#0a0e0a,stroke:#00cd00,color:#23d18b
    style AI fill:#0a0e0a,stroke:#00cdcd,color:#00cdcd
```

> `▓▒░` Sin Docker donde no hace falta, sin runners en el servidor, builds en CI gratis.
> La opción más liviana que cumpla, siempre.

```
┌─────────────────────────────────────────────────────────────────────────┐
│ ASCCI@LABS:~$ git log --stat                                            │
└─────────────────────────────────────────────────────────────────────────┘
```

<p align="center">
  <img height="160" src="https://github-readme-stats.vercel.app/api?username=juan52878911&show_icons=true&hide_border=true&bg_color=0a0e0a&title_color=23d18b&icon_color=00cdcd&text_color=54665a&ring_color=00cd00" alt="Stats"/>
  <img height="160" src="https://github-readme-stats.vercel.app/api/top-langs/?username=juan52878911&layout=compact&hide_border=true&bg_color=0a0e0a&title_color=23d18b&text_color=54665a" alt="Lenguajes"/>
</p>

<p align="center">
  <img height="160" src="https://streak-stats.demolab.com?user=juan52878911&hide_border=true&background=0a0e0a&stroke=00cd00&ring=23d18b&fire=e5e510&currStreakLabel=23d18b&sideLabels=54665a&dates=54665a&currStreakNum=e5e5e5&sideNums=e5e5e5" alt="Racha"/>
</p>

```
└──▓▒░  OWN THE METAL. SHIP THE SYSTEM.  ░▒▓──┘
```
