import openai
import json
from secret_key import openai_api_key
import db_helper

openai.api_key = openai_api_key
def get_answer(question):
    messages = [{'role': 'user', 'content': question}]
    functions = [
        {
            "name": "get_dentist_info",
            "description": """Retorna dados do dentista de acordo com o nome e/ou a especialidade fornecida e se a função retornar 'No records found' significa que não foi encontrado nenhum dado no banco de dados 
            """,
            "parameters": {
                "type": "object",
                "properties": {
                    "name": {
                        "type": "string",
                        "description": "Name of the dentist. Dr. Marcelo Matos",
                    },
                    "specialist": {
                        "type": "string",
                        "description": "Specialist of the dentist. Odontologia",
                    },
                },
                "required": ["name"],
            },
        }
    ]
    response = openai.chat.completions.create(
        model="gpt-3.5-turbo-0613",
        messages=messages,
        functions=functions,
        function_call="auto"
    )
    response_message = response.choices[0].message
    
    if response_message.to_json().find("function_call"):
        available_functions = {
            "get_dentist_info": db_helper.get_dentist_info
        }
        function_name = response_message.function_call.name
        function_to_call = available_functions[function_name]
        function_args = json.loads(response_message.function_call.arguments)
        function_response = function_to_call(function_args)

        messages.append(response_message)
        messages.append({
            "role": "function",
            "name": function_name,
            "content": "Você é uma secretária de uma clinica de odontologia e recebe informações para responder com base nos dados que lhe são dados. Tenha em vista que a coluna link é um link de agendamento. Trate os dados: " + str(function_response),
        })

        second_response = openai.chat.completions.create(
            model="gpt-3.5-turbo-0613",
            messages=messages
        )

        return second_response.choices[0].message.content
    else:
        return response_message.content
   

if __name__ == '__main__':
    print(get_answer("Quero marcar com o João"))
    # print(get_answer("how much was bill gates's due fees in the second semester?"))