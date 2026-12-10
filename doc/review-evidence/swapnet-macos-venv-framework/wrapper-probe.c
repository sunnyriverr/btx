#include <stdio.h>

extern const char *Py_GetVersion(void);

int main(void)
{
    puts(Py_GetVersion());
    return 0;
}
