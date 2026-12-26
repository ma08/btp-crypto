/* Self-test for the AES-NI implementation used by the attacks.
 * Checks full-round AES-128 and AES-256 against FIPS-197 Appendix C vectors. */
#include "aes_intrinsic.h"
#include <stdio.h>
#include <string.h>

static int check(const char *name, const uint8_t *got, const uint8_t *exp)
{
    int ok = memcmp(got, exp, 16) == 0;
    printf("%-8s %s\n", name, ok ? "PASS" : "FAIL");
    return ok;
}

int main(void)
{
    ALIGN16 uint8_t pt[16] = {0x00,0x11,0x22,0x33,0x44,0x55,0x66,0x77,0x88,0x99,0xaa,0xbb,0xcc,0xdd,0xee,0xff};
    ALIGN16 uint8_t k128[16], k256[32], ct[16];
    for (int i = 0; i < 32; i++) { k256[i] = i; if (i < 16) k128[i] = i; }
    const uint8_t exp128[16] = {0x69,0xc4,0xe0,0xd8,0x6a,0x7b,0x04,0x30,0xd8,0xcd,0xb7,0x80,0x70,0xb4,0xc5,0x5a};
    const uint8_t exp256[16] = {0x8e,0xa2,0xb7,0xca,0x51,0x67,0x45,0xbf,0xea,0xfc,0x49,0x90,0x4b,0x49,0x60,0x89};

    int ok = 1;
    AES128_ECB_encrypt(pt, k128, 10, ct); ok &= check("AES-128", ct, exp128);
    AES256_ECB_encrypt(pt, k256, 14, ct); ok &= check("AES-256", ct, exp256);
    return ok ? 0 : 1;
}
