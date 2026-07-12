import uuid

#工具要求
class ToolSpec:
    def __init__(self,name, description, parameters):
        self.name =name
        self.description = description
        self.parameters = parameters
    def to_schema(self):
        return{
            "type":"function",
            "function":{
            "name":self.name,
            "description":self.description,
            "parameters":self.parameters,
            }
        }


#工具调用
class ToolCall:
    def __init__(self, name, arguments,id=None):
        self.name = name
        self.arguments = arguments
        if id is None:
            self.id =uuid.uuid4().hex     
        else:
            self.id = id

#工具调用结果
class ToolResult:
    def __init__(self, tool_name, ok, content, error, tool_call_id=None, details=None, is_error=None, terminate=False):
        self.tool_name = tool_name
        self.ok = ok
        self.content = content
        self.error = error
        self.tool_call_id = tool_call_id    
        if details is None:
            details = {}
        self.details = details
        if is_error is None:
            is_error = not ok
        self.is_error = is_error                                                                                                           
                                                                                                                                        
        self.terminate = terminate  
    @classmethod
    def success(cls, tool_name, content, **kwargs):                                                                                    
        return cls(                                                                                                                    
             tool_name=tool_name,                                                                                                       
             ok=True,                                                                                                                   
             content=content,                                                                                                           
             error=None,                                                                                                                
             **kwargs,  
        )    
    @classmethod
    def error(cls,tool_name,error,**kwargs):
        return cls(
            tool_name=tool_name,
            ok=False,
            content = "",
            error=error,
            **kwargs, 
    )