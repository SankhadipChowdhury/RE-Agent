#include <stdio.h>
#include <string.h>

int main(int argc, char *argv[])
{
    char password[] = "CTFlearn{sankhadip_test_password}";

    if (argc < 2)
    {
        printf("Usage: %s <password>\n", argv[0]);
        return 1;
    }

    if (strcmp(argv[1], password) == 0)
    {
        printf("Correct Password!\n");
        printf("FLAG{easy_reverse_success}\n");
    }
    else
    {
        printf("Wrong Password!\n");
    }

    return 0;
}
