from collections.abc import Callable
from functools import partial
from functui import Compositor, open_terminal, Layout, HOLLYWOOD_HACKER_THEME, ColorTheme, Layout
from functui._classes import Frame, StyleRule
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

def pseudo_random(seed):
    a = 1664525
    c = 1013904223
    m = 2**32

    return (a * seed + c) % m

def view_hacker_code(tick_offset: int, m: Model):
    lines_to_show = 20
    start = (m.tick + tick_offset)% (len(HACKER_CODE_LINES) - lines_to_show)
    end = start + lines_to_show - 1
    return raw_text("\n".join(HACKER_CODE_LINES[start:end])) | constrain(hmin=70)


CHARS = "ABCDEFGHIJKLMNOPQRSUVWXYZ1234567890#$"
TRAIL_LEN = 50

def view_matrix(tick_offset: int, m: Model):
    # get trails


    def _render(frame: Frame, box: Box):
        LOOK_BACK = box.height
        end_tick = m.tick + tick_offset + LOOK_BACK
        start_tick = end_tick - LOOK_BACK

        for i in range(start_tick, end_tick):
            rng = random.Random(i)
            if rng.random() > 0.8:
                continue

            trail_offset=rng.randint(0, box.width)
            trail_progress=end_tick-i

            for _ in range(trail_progress):
                rng.randint(0, 1)

            for y in range(TRAIL_LEN):
                ran_index = rng.randint(0, len(CHARS) -1)
                frame.draw_pixel(CHARS[ran_index], Coordinate(x=trail_offset, y=trail_progress-TRAIL_LEN).down(y) + box.position)


    return Layout(
        func=view_matrix,
        min_size=lambda __, _: Rect(50, 10),
        render=partial(_render)
    ) | constrain(hmin=80, vmin=20)


def view(m: Model):
    children = []
    for window in [Window(0, 0, partial(view_matrix, 1))]:
        children.append(
            window.view(m)
                | bg_fill
                | border
                | shrink
                | padding(left=int(window.pos_x * 60), top=int(window.pox_y * 15))
            )

    return static_box(children) | bg_fill | style(StyleRule(fg=m.theme.base.foreground, bg=m.theme.base.background))

@dataclass
class AppTheme:
    base: ColorTheme

@dataclass
class Window:
    pos_x: float
    pox_y: float
    view: Callable[[Model], Layout]

@dataclass
class Model:
    theme: AppTheme
    windows: list[Window] = field(default_factory=list)
    tick: int = 0

m = Model(
    theme=AppTheme(base=HOLLYWOOD_HACKER_THEME),
)

compositor = Compositor({"main": lambda: view(m)})
MAX_WINDOWS = 10
MIN_WINDOWS = 5
ALL_WINDOWS = [
    view_hacker_code,
    view_matrix
]

with open_terminal() as term:
    while True:
        result = compositor.render(term)

        event = term.wait_for_input()

        if event.key_event == "ctrl+c":
            break

        m.tick += 1

        # add or remove windows
        if m.tick % 10 == 0:
            # remove window
            for i in range(len(m.windows)):
                if len(m.windows) > MIN_WINDOWS and random.random() <= 0.3:
                    del m.windows[i]
                    break
            # add window
            if len(m.windows) < MAX_WINDOWS and random.random() <= 0.9:
                m.windows.append(
                    Window(random.random(), random.random(), partial(random.choice(ALL_WINDOWS), random.randint(0, 512)))
                )


