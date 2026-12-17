/*
 * Host stand-in for <zephyr/kernel.h>, for the host-only suites in this
 * directory. Deliberately empty: it is only on the include path of sources
 * that include the header but use nothing from it (ecg_algorithm.c). A source
 * that needs a real kernel API must fail to compile here rather than run
 * against a fake one.
 */
#pragma once
