FORBIDDEN = ["drop", "delete", "truncate", "update", "insert", "alter", "grant", "create"]                                                                                              
import re
def validate(sql: str) -> str:
    cleanSQL = sql.strip()
    if not cleanSQL:
        raise ValueError("Query cannot be empty")
    
    cleanSQL = cleanSQL.rstrip(";")

    if ";" in cleanSQL:
        raise ValueError("Multiple SQL statements are not allowed!")
    
    if not cleanSQL.lower().startswith("select"):
        raise ValueError("Only Select queries are allowed")
    
    words = re.findall(r"\b\w+\b", cleanSQL.lower())

    for word in words:
        if word in FORBIDDEN:
            raise ValueError("Forbidden word in this query")
    
    if "limit" not in words:
        cleanSQL += " limit 100"
    
    return cleanSQL

