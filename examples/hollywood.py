from collections.abc import Callable
from functools import partial
from functui import Compositor, open_terminal, Layout, HOLLYWOOD_HACKER_THEME, ColorTheme, Layout
from functui._classes import ComputedStyle, Frame, StyleRule, clamp
from functui._color import rgb, rgba
from functui._geometry import Box, Coordinate, Rect
from functui.nodes import *
from dataclasses import dataclass, field
import random

HACKER_CODE = r"""
/*
 * ============================================================
 * PROJECT: GHOST_PROTOCOL
 * CLASSIFICATION: TOP SECRET // LEVEL 09
 * OPERATOR: UNKNOWN
 * STATUS: ACTIVE
 * ============================================================
 */

#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <unistd.h>
#include <openssl/aes.h>
#include <openssl/sha.h>

#define SYSTEM_ID       "0x7F3A9C21"
#define ENCRYPTION_KEY  "GHOST_X_991_ALPHA"
#define ACCESS_LEVEL    0x09
#define MAX_NODES       4096
#define CORE_TEMP       87.6

typedef unsigned long long quantum_id;

typedef struct {
    char hostname[64];
    char ip_address[32];
    uint32_t security_level;
    uint8_t encrypted;
    quantum_id node_signature;
} SYSTEM_NODE;

static int firewall_status = 1;
static int stealth_mode = 1;
static int trace_detected = 0;
static uint64_t packet_counter = 0;

void initialize_ghost_engine(void);
void decrypt_neural_matrix(uint8_t *buffer);
void establish_secure_tunnel(const char *target);
void bypass_firewall(SYSTEM_NODE *node);
void generate_quantum_signature(void);
void erase_digital_footprint(void);

int main(int argc, char **argv)
{
    printf("\n[ GHOST PROTOCOL INITIALIZING ]\n");
    printf("[ SYSTEM ID: %s ]\n", SYSTEM_ID);

    initialize_ghost_engine();

    printf("\n[*] Loading encrypted modules...\n");
    printf("[+] AES-256 subsystem ........ ONLINE\n");
    printf("[+] Neural interface ......... ONLINE\n");
    printf("[+] Quantum entropy ......... STABLE\n");
    printf("[+] Stealth engine .......... ACTIVE\n");

    sleep(1);

    SYSTEM_NODE target = {
        .hostname = "BLACKBOX-OMEGA",
        .ip_address = "192.0.2.77",
        .security_level = 9,
        .encrypted = 1,
        .node_signature = 0xDEADBEEF991A
    };

    printf("\n[*] Target identified: %s\n", target.hostname);
    printf("[*] Resolving node signature...\n");

    generate_quantum_signature();

    printf("[!] Firewall detected: LEVEL 09\n");
    printf("[*] Initializing countermeasures...\n");

    bypass_firewall(&target);

    establish_secure_tunnel(target.ip_address);

    printf("\n[+] Connection established.\n");
    printf("[+] Handshake: 0xF9A82C77\n");
    printf("[+] Encryption: AES-256-GCM\n");

    for (int i = 0; i < 10; i++) {
        packet_counter += 0xFF91;
        printf("[STREAM] PACKET_%04d :: 0x%llX\n",
               i, packet_counter);
        usleep(150000);
    }

    printf("\n[*] Scanning encrypted data sectors...\n");
    printf("[+] Sector 0x001 :: LOCKED\n");
    printf("[+] Sector 0x002 :: DECRYPTED\n");
    printf("[+] Sector 0x003 :: ACCESS GRANTED\n");
    printf("[+] Sector 0x004 :: UNKNOWN SIGNATURE\n");

    uint8_t neural_buffer[MAX_NODES];

    memset(neural_buffer, 0xFF, sizeof(neural_buffer));

    decrypt_neural_matrix(neural_buffer);

    printf("\n[!] WARNING: TRACE SIGNATURE DETECTED\n");
    printf("[*] Activating emergency stealth protocol...\n");

    erase_digital_footprint();

    printf("[+] Memory sectors overwritten.\n");
    printf("[+] Session logs purged.\n");
    printf("[+] Trace counter reset.\n");

    printf("\n====================================\n");
    printf("   GHOST PROTOCOL :: SESSION CLOSED\n");
    printf("   OPERATION STATUS: COMPLETE\n");
    printf("====================================\n");

    return 0;
}

void initialize_ghost_engine(void)
{
    printf("[BOOT] Initializing kernel interface...\n");
    printf("[BOOT] Allocating virtual memory...\n");
    printf("[BOOT] Loading cryptographic libraries...\n");
    printf("[BOOT] System integrity: VERIFIED\n");
}

void generate_quantum_signature(void)
{
    uint64_t signature = 0xA91F3C77DE882109;

    signature ^= 0xFF00AA1199;
    signature <<= 7;
    signature |= 0x01;

    printf("[+] Quantum signature: %llX\n", signature);
}

void bypass_firewall(SYSTEM_NODE *node)
{
    printf("[FIREWALL] Analyzing security architecture...\n");
    printf("[FIREWALL] Node security: %d\n", node->security_level);

    firewall_status = 0;

    printf("[FIREWALL] Simulation override complete.\n");
}

void establish_secure_tunnel(const char *target)
{
    printf("[TUNNEL] Routing through encrypted gateway...\n");
    printf("[TUNNEL] Remote node: %s\n", target);
    printf("[TUNNEL] Protocol: GHOST/UDP-9\n");
}

void decrypt_neural_matrix(uint8_t *buffer)
{
    printf("[NEURAL] Reconstructing data matrix...\n");

    for (int i = 0; i < 32; i++) {
        buffer[i] ^= (uint8_t)(i * 0x3F);
    }

    printf("[NEURAL] Matrix reconstruction: 100%%\n");
}

void erase_digital_footprint(void)
{
    printf("[CLEANUP] Terminating virtual processes...\n");
    printf("[CLEANUP] Removing temporary signatures...\n");

    trace_detected = 0;
    stealth_mode = 1;
}
"""
HACKER_CODE_LINES = HACKER_CODE.splitlines()

LOADING_LABELS = [
    "Executing DDOS",
    "Downloading Virus",
    "Installing Exploit",
    "Searching",
    "KeyGen",
    "Extracting",
    "Installing libquantum",
    "Processing potential matches",
    "Analyzing Security Architecture",
    "Purging Logs",
    "Establishing Connection",
]

import hashlib

def pseudo_random(seed: int) -> int:
    hash_bytes = hashlib.sha256(str(seed).encode()).digest()
    hash_int = int.from_bytes(hash_bytes[:8], byteorder="big")

    return hash_int

def window_at(x: float, y: float):
    def _window_at(child: Layout):
        def _render(frame: Frame, box: Box):
            min_size = child.min_size(frame.measure_text, box.rect)
            width = clamp(box.width - min_size.width, 10, 9999)
            height = clamp(box.height - min_size.height, 10, 9999)
            box = Box(
                width=min_size.width,
                height=min_size.height,
                position=box.position + Coordinate(int(width * x), int(height * y))
            )
            child.render(frame, box)
        return Layout(
            func=window_at,
            min_size=child.min_size,
            render=partial(_render)
        )
    return _window_at

def view_hacker_code(tick: int, start_tick: int, m: Model):
    lines_to_show = 40
    start = (tick)% (len(HACKER_CODE_LINES) - lines_to_show)
    end = start + lines_to_show - 1
    return raw_text("\n".join(HACKER_CODE_LINES[start:end])) | constrain(hmin=70)

def view_loading(tick: int, start_tick: int, m: Model):
    dt = tick - start_tick
    children = [text("PROCESS INITIATED\n===========================")]
    for i in range(int(dt)):
        uid = pseudo_random(start_tick + i)
        if uid % 100 > 10 and len(children) > 5:
            continue

        speed = (uid % 100) + 1

        label_i = pseudo_random(uid) % (len(LOADING_LABELS)-1)
        children.append(
            hbox_flex([
                raw_text(f"{LOADING_LABELS[label_i]} ["),
                hguage_dots((dt-i)/speed) | flex,
                raw_text("]"),
            ])
        )

    return vbox(
        children
    ) | constrain(hmin=50, hmax=80)


CHARS = "ABCDEFGHIJKLMNOPQRSUVWXYZ1234567890#$"
TRAIL_LEN = 10

def view_matrix(tick: int, start_tick: int, m: Model):
    def _render(frame: Frame, box: Box):
        LOOK_BACK = box.height + TRAIL_LEN
        end_tick = tick + + LOOK_BACK
        start_tick = end_tick - LOOK_BACK

        for i in range(start_tick, end_tick):
            if (pseudo_random(i) % 100) > 80:
                continue

            trail_offset=pseudo_random(i) % box.width
            trail_progress=end_tick-i

            for y in range(TRAIL_LEN):
                coord = Coordinate(x=trail_offset, y=trail_progress-TRAIL_LEN).down(y) + box.position
                if coord.y < box.top:
                    continue
                if coord.y >= box.bottom:
                    break
                ran_index = pseudo_random(i-trail_progress-y) % (len(CHARS) - 1)
                f = frame.with_style(
                        ComputedStyle(
                            bg=frame.default_style.bg,
                            fg=m.theme.base.foreground.overlay(rgba(0, 0, 0, (TRAIL_LEN-y)/TRAIL_LEN))
                        )
                )
                f.draw_pixel(CHARS[ran_index], coord)

    return Layout(
        func=view_matrix,
        min_size=lambda __, _: Rect(1, 1),
        render=partial(_render)
    ) | constrain(hmin=80, vmin=20)


def view(m: Model):
    children = [
        m.bg_window.config.view(m.tick + m.bg_window.tick_offset, m.bg_window.start_tick, m)
    ]
    for window in m.windows:
        children.append(
            window.config.view(m.tick + window.tick_offset, window.start_tick, m)
                | bg_fill
                | border_with_title(text(window.name))
                | window_at(window.pos_x, window.pos_y)
        )

    return static_box(children) | bg_fill | style(StyleRule(fg=m.theme.base.foreground, bg=m.theme.base.background))

@dataclass
class AppTheme:
    base: ColorTheme

@dataclass
class Window:
    pos_x: float
    pos_y: float
    start_tick: int
    """Includes offset"""
    tick_offset: int
    config: WindowConfig
    name: str

@dataclass
class WindowConfig:
    names: list[str]
    view: Callable[[int, int, Model], Layout]

    def to_window(self, start_tick: int, tick_offset: int):
        return Window(
            pos_x=random.random(),
            pos_y=random.random(),
            start_tick=start_tick,
            tick_offset=tick_offset,
            config=self,
            name=random.choice(self.names)
        )

MAX_WINDOWS = 7
MIN_WINDOWS = 5
ALL_WINDOWS = [
    WindowConfig(["FILES"], view_hacker_code),
    WindowConfig(["MATRIX"], view_matrix),
    WindowConfig(["INSTALLATION SUBPROCESS", "LAUNCHER.EXE"], view_loading),
]

@dataclass
class Model:
    theme: AppTheme
    bg_window: Window = field(default_factory=lambda: ALL_WINDOWS[0].to_window(0, 0))
    windows: list[Window] = field(default_factory=list)
    tick: int = 0


m = Model(
    AppTheme(base=HOLLYWOOD_HACKER_THEME),
)


compositor = Compositor({"main": lambda: view(m)})

with open_terminal() as term:
    while True:
        result = compositor.render(term)

        event = term.wait_for_input()

        if event.key_event == "ctrl+c":
            break

        m.tick += 1

        if m.tick % 87 == 0:
            m.bg_window = random.choice(ALL_WINDOWS).to_window(m.tick, 0)

        # add or remove windows
        if m.tick % 20 == 0:
            # remove window
            for i in range(len(m.windows)):
                if len(m.windows) > MIN_WINDOWS and random.random() <= 0.3:
                    del m.windows[i]
                    break
            # add window
            if len(m.windows) < MAX_WINDOWS and random.random() <= 0.9:
                tick_offset = random.randint(0, 512)
                config = random.choice(ALL_WINDOWS)
                m.windows.append(
                        config.to_window(tick_offset + m.tick, tick_offset)
                )


