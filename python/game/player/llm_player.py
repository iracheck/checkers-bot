from game.player.player import Player
from game.board import Board
from game.move import Move

import os
from dotenv import load_dotenv

from google import genai

class LLMPlayer(Player):
    def __init__(self, color, max_attempts=5):
        super().__init__(color=color)

        self.max_attempts = max_attempts

    def index_moves(self, board: Board) -> dict:
            valid_moves = board.get_every_legal(self.color)
            indexed_moves = {}
            index = 0
    
            for move in valid_moves:
                if len(valid_moves[move]) == 0:
                    continue
    
                for option in valid_moves[move]:
                    index += 1
                    indexed_moves[index] = option
    
            return indexed_moves
        
        
    def assemble_message(self, board: Board, indexed_moves: dict) -> str:
        msg = f"""You are playing a game of checkers as player {self.color}. Here is the current board state:\n\n
        {board}\n\n 
        Here are the following moves you have avaliable: \n
        {indexed_moves}\n\n
        To choose a move, return only the index of the move you'd like to make (e.g. 1). Do not give an explanation. Return 0 on failure."""
        
        return msg

    def get_move(self, board: Board, turn: int) -> Move:
        indexed_moves = self.index_moves(board)
        message = self.assemble_message(board, indexed_moves)

        for attempts in range(0, self.max_attempts):
            msg = self.query(message, print_response=True)

            try:
                msg = int(msg)
            except:
                print("[LLM WARNING] LLM returned an invalid response.")
                continue

            if msg not in indexed_moves:
                print("[LLM WARNING] LLM returned an out of bounds response.")
                continue
            return indexed_moves[msg]             

        raise RuntimeError(f"LLM failed to return a valid move after {self.max_attempts} attempts.")

    def query(self, message, print_response=False):
        raise NotImplementedError()

    def initialize_llm(self):
        raise NotImplementedError()

class GeminiPlayer(LLMPlayer):
    def __init__(self, color="B"):
        super().__init__(color=color)
        self.client = self.initialize_llm()

        if self.client is None:
            raise RuntimeError("Tried to initialize a Gemini client, but failed. Is the API key missing or incorrect?")

        
    def initialize_llm(self):
        load_dotenv()
        
        client = None
        print("Trying to initialize a Gemini client...")
        key = os.getenv("GEMINI_API_KEY")

        if key is None:
            return None
        
        return genai.Client(api_key=key)
        
    def query(self, prompt: str, llm_model="gemini-2.5-flash-lite", print_response=False):
        response = self.client.models.generate_content(model=llm_model, contents=prompt)

        if print_response:
            print(response.text)
        
        return response.text
        
