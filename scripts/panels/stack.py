"""Every technology as a chip, one sheet per field. Logos from Simple Icons (CC0)."""
import json

from .kit import C, HERE, Panel, n, width

LOGO = json.loads((HERE / "logos.json").read_text(encoding="utf-8"))
# Sheets are shown two in a row, so neighbours share a height. "logo:Label", or just "Label".
SHEETS = [
    ("languages", "Languages", "python:Python|typescript:TypeScript|javascript:JavaScript|dart:Dart|cplusplus:C++20|c:C|rust:Rust|go:Go|dotnet:C#|kotlin:Kotlin|gnubash:Bash|PowerShell|solidity:Solidity|SQL|MQL5|Assembly|html5:HTML|css:CSS|webassembly:WebAssembly"),
    ("frameworks", "Frameworks and backend", "fastapi:FastAPI|flask:Flask|django:Django|express:Express|nodedotjs:Node.js|nestjs:NestJS|dotnet:.NET 8|react:React|nextdotjs:Next.js|vuedotjs:Vue|vite:Vite|tailwindcss:Tailwind|flutter:Flutter|qt:Qt|gRPC|WebSocket|REST|trpc:tRPC|graphql:GraphQL"),
    ("databases", "Databases and messaging", "postgresql:PostgreSQL|mongodb:MongoDB|redis:Redis|sqlite:SQLite|mysql:MySQL|clickhouse:ClickHouse|influxdb:InfluxDB|TimescaleDB|duckdb:DuckDB|apachearrow:Arrow|Parquet|supabase:Supabase|rabbitmq:RabbitMQ|apachekafka:Kafka|NATS|sqlalchemy:SQLAlchemy|drizzle:Drizzle"),
    ("devops", "DevOps and infrastructure", "docker:Docker|kubernetes:Kubernetes|linux:Linux|nginx:Nginx|amazonwebservices:AWS|githubactions:GitHub Actions|terraform:Terraform|ansible:Ansible|grafana:Grafana|prometheus:Prometheus|sentry:Sentry|cloudflare:Cloudflare|Helm|GitLab CI|Loki|Caddy|Traefik|Hetzner"),
    ("embedded", "Embedded and hardware", "espressif:ESP32|stmicroelectronics:STM32|arduino:Arduino|raspberrypi:Raspberry Pi|RP2040|AVR|FreeRTOS|Zephyr|ESP-IDF|platformio:PlatformIO|kicad:KiCad|I2C|SPI|I2S|JTAG|SWD|OTA|Secure boot"),
    ("industrial", "Industrial and wireless", "Modbus TCP|Modbus RTU|RS-485|PLC|HMI|mqtt:MQTT|CoAP|bluetooth:Bluetooth LE|Wi-Fi CSI|UWB|LoRaWAN|NB-IoT|SNMP|PC/SC|NFC|GNSS|IMU|Steppers and servos"),
    ("automotive", "Automotive and ECU", "CAN bus|UDS ISO 14229|OBD-II|KWP2000|J1939|DoIP|J2534|K-Line|Bosch EDC17|MED17|SIMOS|Delphi|WinOLS|TunerPro|ECM Titanium|PCMFlash|DBC|BLF|Vector CANoe"),
    ("reverse", "Reverse engineering", "Ghidra|IDA Pro|Radare2|Binary Ninja|x64dbg|WinDbg|GDB|OpenOCD|J-Link|arm:Arm Cortex|TriCore|PowerPC|RH850|x86-64|RISC-V|MIPS|wireshark:Wireshark|LLDB|JEB|Lauterbach"),
    ("trading", "Trading and crypto", "binance:Binance|Bybit|OKX|Hyperliquid|IBKR|MetaTrader 5|tradingview:TradingView|Databento|ethereum:Ethereum|solana:Solana|Anchor|web3dotjs:Web3|Foundry|Hardhat|DeFi|MEV"),
    ("ai", "AI and data", "pytorch:PyTorch|tensorflow:TensorFlow|scikitlearn:scikit-learn|huggingface:Transformers|onnx:ONNX|ollama:Ollama|modelcontextprotocol:MCP|OpenAI API|anthropic:Anthropic API|pandas:Pandas|numpy:NumPy|polars:Polars|scipy:SciPy|jupyter:Jupyter|XGBoost|CatBoost"),
    ("vision", "Vision, 3D and CAD", "opencv:OpenCV|ArUco|threedotjs:three.js|webgl:WebGL|Manifold|trimesh|Shapely|CloudCompare|KiCad boards|3MF|STL|Point clouds|ICP"),
    ("security", "Security and compliance", "EN 18031|EU CRA|SBOM CycloneDX|SARIF|owasp:OWASP ASVS|CVSS 4.0|HMAC|RSA / ECDSA|AES|SPF|DKIM|DMARC|MTA-STS"),
    ("apps", "Desktop and mobile", "WPF|WebView2|WMI|qt:Qt 6|PySide6|electron:Electron|NSIS|flutter:Flutter|Riverpod|BLoC|android:Android|jetpackcompose:Compose|Health Connect|Browser extensions"),
    ("tools", "Tools and services", "git:Git|github:GitHub|VS Code|vim:Vim|Postman|selenium:Selenium|Playwright|pytest:pytest|vitest:Vitest|ruff:Ruff|cmake:CMake|ffmpeg:FFmpeg|telegram:Telegram|stripe:Stripe|firebase:Firebase"),
]
COLOR = dict(zip(
    "python typescript javascript dart cplusplus c rust go dotnet kotlin gnubash solidity html5 css webassembly fastapi flask nodedotjs nestjs react vuedotjs vite tailwindcss flutter qt trpc graphql postgresql mongodb redis sqlite mysql "
    "clickhouse influxdb duckdb supabase rabbitmq sqlalchemy drizzle docker kubernetes linux nginx amazonwebservices githubactions terraform ansible grafana prometheus sentry cloudflare espressif stmicroelectronics arduino raspberrypi "
    "platformio kicad mqtt bluetooth arm wireshark binance tradingview ethereum solana web3dotjs pytorch tensorflow scikitlearn huggingface onnx anthropic pandas numpy polars scipy jupyter opencv webgl owasp electron android "
    "jetpackcompose git selenium pytest vitest ruff cmake ffmpeg telegram stripe firebase vim".split(),
    "#5aa2dc #4c8fe0 #f7df1e #2bb7f6 #5c9bd8 #a8b9cc #e8a57c #00add8 #9b7bff #a97bff #6fd04f #b8bcc8 #f0653a #7a6be0 #8577f0 #12b39c #4fc3d0 #6cc24a #ff4d6d #61dafb #4fc08d #a06bff #38bdf8 #54c5f8 #41cd52 #4a9ce0 #f04bb0 #6f9fd8 #4fae52 #ff5a4c #5fa8d8 #5b9bd0 "
    "#faff69 #4fa8ff #fff000 #3ecf8e #ff7a2e #e0584a #c5f74f #2f9bf0 #5a8cf0 #fcc624 #23a85a #ff9d2e #4c9bff #9568e0 #ff5c5c #f58a42 #f0653f #b48be0 #f69a3c #f0463c #4fb8e8 #22a8ad #e0436a "
    "#f79433 #6b8fe0 #a56bd8 #3d8bff #22a8d8 #4a90f0 #f0b90b #d9dcea #8c9cf0 #14f195 #f56b3c #ee5c3c #ff8f1f #f79a3c #ffd21e #9aa4b8 #d99a78 #b06be0 #5fa8f0 #4f9bff #7ab8f0 #f58a3c #7ee08a #d04a3c #b8b0ff #6ad8e8 #5fd88c "
    "#4285f4 #f05a3c #54c04a #3fa8e0 #8fd84a #d7ff64 #3f8fe8 #35b050 #37aee2 #8a83ff #ffa61e #3cb05a".split()))
W, CH, FS, X0 = 415, 27, 12.3, 18


def rows(items):
    out, line, x = [], [], X0
    for it in items:
        slug, _, label = it.rpartition(":")
        w = width(label, FS) + (36 if slug else 28)
        if line and x + w > W - X0 + 1:
            out.append(line)
            line, x = [], X0
        line.append((slug, label, x, w))
        x += w + 7
    return out + [line]


def draw(_):
    total, done = 0, [(k, t, rows(s.split("|"))) for k, t, s in SHEETS]
    for i, (key, title, lines) in enumerate(done):
        most = max(len(lines), len(done[i ^ 1][2]))
        H = 54 + most * (CH + 7) + 11
        p = Panel(f"stack-{key}", W, H, f"{title}: " + ", ".join(label for ln in lines for _, label, _, _ in ln))
        p.board(holes=False)
        p.text(X0 + 1, 34, title, 17, "silk", "d")
        p += f'<path d="M{n(X0 + 13 + width(title, 17, "d"))} 28.5H{W - 26}" stroke="{C["trace2"]}" stroke-width="2"/><circle cx="{W - 22}" cy="28.5" r="4" fill="none" stroke="{C["gold"]}" stroke-width="2.2"/>'
        p.pulse(f"M{n(X0 + 13 + width(title, 17, 'd'))} 28.5H{W - 26}", 5.6, -.4 * i, w=2, dash=12)
        p.rule("@keyframes lit{0%,8%,100%{stroke-opacity:0}4%{stroke-opacity:1}}.lit{animation:lit 9s linear infinite}")
        y, k = 52, 0
        for ln in lines:
            for slug, label, x, w in ln:
                p += f'<rect x="{n(x)}" y="{y}" width="{n(w)}" height="{CH}" rx="6" fill="{C["cell"]}" stroke="{C["trace"]}" stroke-width="1.2"/>'
                p += f'<rect class="lit" x="{n(x)}" y="{y}" width="{n(w)}" height="{CH}" rx="6" fill="none" stroke="{C["gold"]}" stroke-width="1.6" stroke-opacity="0" style="animation-delay:{k * .22 - 9:.2f}s"/>'
                if slug:
                    p += f'<path d="{LOGO[slug][1]}" transform="translate({n(x + 8)} {n(y + CH / 2 - 7)})scale(.583)" fill="{COLOR.get(slug, C["silk"])}"/>'
                else:
                    p += f'<circle cx="{n(x + 12)}" cy="{n(y + CH / 2)}" r="3.1" fill="none" stroke="{C["gold"]}" stroke-width="2"/>'
                p.text(x + (28 if slug else 20), y + 17.8, label, FS, "silk")
                k += 1
            y += CH + 7
        total += p.save()
    return [total]
