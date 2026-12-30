// Rune's CredentialHost sets AfterFirstUnlock and replaces by account alone.
// A checkpoint must be device-only and a delayed writer must not undo discard.
// Only opaque scope and epoch hashes leave the protected value. One SecItem
// operation publishes the complete projection, including its outcome marker.
#include <CoreFoundation/CoreFoundation.h>
#include <Security/Security.h>
#include <stddef.h>
#include <stdint.h>
#include <string.h>

static int valid_hash(const uint8_t *p, size_t n) {
    if (!p || n != 64) return 0;
    for (size_t i = 0; i < n; i++) {
        if (!(p[i] >= '0' && p[i] <= '9') && !(p[i] >= 'a' && p[i] <= 'f')) return 0;
    }
    return 1;
}

static CFMutableDictionaryRef scope_query(const uint8_t *scope, size_t n) {
    if (!valid_hash(scope, n)) return NULL;
    CFStringRef account = CFStringCreateWithBytes(NULL, scope, n, kCFStringEncodingASCII, false);
    if (!account) return NULL;
    CFMutableDictionaryRef query = CFDictionaryCreateMutable(NULL, 0,
        &kCFTypeDictionaryKeyCallBacks, &kCFTypeDictionaryValueCallBacks);
    if (query) {
        CFDictionarySetValue(query, kSecClass, kSecClassGenericPassword);
        CFDictionarySetValue(query, kSecAttrService, CFSTR("ichor.rune.inspector.v1"));
        CFDictionarySetValue(query, kSecAttrAccount, account);
        CFDictionarySetValue(query, kSecUseDataProtectionKeychain, kCFBooleanTrue);
        CFDictionarySetValue(query, kSecAttrSynchronizable, kCFBooleanFalse);
        CFDictionarySetValue(query, kSecAttrAccessible, kSecAttrAccessibleWhenPasscodeSetThisDeviceOnly);
    }
    CFRelease(account);
    return query;
}

int32_t ichor_draft_read(const uint8_t *scope, size_t n, uint8_t *out, size_t capacity) {
    if (!out) return -1;
    CFMutableDictionaryRef query = scope_query(scope, n);
    if (!query) return -1;
    CFDictionarySetValue(query, kSecReturnData, kCFBooleanTrue);
    CFTypeRef result = NULL;
    OSStatus status = SecItemCopyMatching(query, &result);
    CFRelease(query);
    int32_t count = status == errSecItemNotFound ? 0 : status == errSecMissingEntitlement ? -2 : -1;
    if (status == errSecSuccess && result && CFGetTypeID(result) == CFDataGetTypeID()) {
        CFIndex length = CFDataGetLength(result);
        if (length > 0 && (size_t)length <= capacity && length <= INT32_MAX) {
            CFDataGetBytes(result, CFRangeMake(0, length), out);
            count = (int32_t)length;
        }
    }
    if (result) CFRelease(result);
    return count;
}

int32_t ichor_draft_replace(const uint8_t *scope, size_t n, const uint8_t *prior, size_t old_n,
                            const uint8_t *epoch, size_t new_n, const uint8_t *data, size_t length, uint32_t retiring) {
    if ((old_n && !valid_hash(prior, old_n)) || !valid_hash(epoch, new_n) ||
            !data || !length || length > 16384) return 0;
    CFMutableDictionaryRef query = scope_query(scope, n);
    if (!query) return 0;
    CFDataRef old = old_n ? CFDataCreate(NULL, prior, old_n) : NULL;
    CFDataRef next = CFDataCreate(NULL, epoch, new_n);
    CFDataRef value = CFDataCreateWithBytesNoCopy(NULL, data, length, kCFAllocatorNull);
    OSStatus status = errSecParam;
    if (next && value && (old || retiring)) {
        // Revocation replaces any epoch with a non-secret tombstone without
        // decrypting data the user is no longer allowed to see.
        if (!retiring) CFDictionarySetValue(query, kSecAttrGeneric, old);
        const void *keys[] = { kSecAttrGeneric, kSecValueData };
        const void *values[] = { next, value };
        CFDictionaryRef changes = CFDictionaryCreate(NULL, keys, values, 2,
            &kCFTypeDictionaryKeyCallBacks, &kCFTypeDictionaryValueCallBacks);
        if (changes) {
            status = SecItemUpdate(query, changes);
            CFRelease(changes);
        }
    }
    // Never upsert a missed conditional update. A fresh tombstone also
    // fences a writer that originally read no item.
    if (next && value && ((!old_n && !retiring) || (retiring && status == errSecItemNotFound))) {
        CFDictionarySetValue(query, kSecAttrGeneric, next);
        CFDictionarySetValue(query, kSecValueData, value);
        status = SecItemAdd(query, NULL);
    }
    if (value) CFRelease(value);
    if (next) CFRelease(next);
    if (old) CFRelease(old);
    CFRelease(query);
    return status == errSecSuccess ? 1 : 0;
}
