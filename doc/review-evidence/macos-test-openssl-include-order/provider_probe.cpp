#include <openssl/crypto.h>
#include <openssl/opensslv.h>
#include <openssl/ssl.h>
#include <openssl/x509.h>
#include <cstdio>

int main()
{
    X509* certificate = X509_new();
    if (!certificate) return 1;
    X509_NAME* subject = X509_get_subject_name(certificate);
    const int named = X509_NAME_add_entry_by_txt(
        subject, "CN", MBSTRING_ASC,
        reinterpret_cast<const unsigned char*>("127.0.0.1"), -1, -1, 0);
    SSL_CTX* context = SSL_CTX_new(TLS_method());
    const bool matched = context && named == 1
        && OPENSSL_VERSION_MAJOR == OPENSSL_version_major();
    std::printf("header=%d.%d.%d library=%u.%u.%u\n",
                OPENSSL_VERSION_MAJOR, OPENSSL_VERSION_MINOR, OPENSSL_VERSION_PATCH,
                OPENSSL_version_major(), OPENSSL_version_minor(), OPENSSL_version_patch());
    SSL_CTX_free(context);
    X509_free(certificate);
    return matched ? 0 : 1;
}
