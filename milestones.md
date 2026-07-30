1. Be able to create flashcards manually by inputting a question/definition then answer/term on the other side.
        Create the structure of the flashcard by creating an object and database for it. 
        Create a function to create a new flashcard and add details to it.
        Create a function that shows both front and back side(for now).
        
2.  Be able to rate if Unfamilliar/Forgotten/Familliar/Mastered and implement an algorithm to show and repeat base on the rating.
        Add a function to rate them and log it.
        Add a function to automatically proceed to the next one after rating.
        Deploy the computation so that it performs spaced repetition.

3. Be able to see which cards are due for review today.
        Add a function that queries cards where next_review_date <= today.
        Use this list as the review session's queue for normal (non-exam) mode.

4. Be able to interact with the flashcard visually
        Add a simple placeholder for the flashcard.

5. Be anle to have a new mode which is exam mode. 
        Create a mode to give a choice to the user to use the flashcard regardless of the due dates. 

6.  Be able to create decks and categorize flashcards.
7.  Be able to delete/modify flashcards and decks.