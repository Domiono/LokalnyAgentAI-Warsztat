#ifndef BOB_MODEL_CORE_H
#define BOB_MODEL_CORE_H
int bob_open(const char *model,const char *cache);
char *bob_ask(const char *system_json,const char *user_json,const char *schema);
char *bob_cancel_probe(const char *system_json,const char *user_json);
int bob_last_error(void);
void bob_close(void);
#endif
