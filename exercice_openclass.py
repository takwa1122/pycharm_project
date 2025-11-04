# class Wings:
#     def fly(self):
#         print("Je vole !")
# class Parrot:
#     def __init__(self):
#         self.wings = Wings()
#
#
# class Penguin:
#     pass
#
# parrot=Parrot()
# parrot.wings.fly()


class Passenger:
    def __init__(self, bag):
        self.bag= bag
    def fly_in(self):
        try:
            self.bag["passport"]
        except KeyError:
            print("Pas de passport.")
        else:
            print("Je prend l'avion.")
bag={"clothing": 10}
passenger =Passenger(bag=bag)
passenger.fly_in()

