#!/usr/bin/python3
import os
import time
import subprocess
from tkinter import *
from tkinter import messagebox
import sys

sys.path.append('../')

# from PIL import Image,ImageTk

connexion_ok = False

# install pyserial if package dont present
#try:
#    import esptool
#except ImportError as e:
#    os.system('python -m pip install esptool')
#    pass  # module doesn't exist, deal with it.
#try:
#    import pyserial
#except ImportError as e:
#    os.system('python -m pip install pyserial')
#    pass  # module doesn't exist, deal with it.


# try:
#    with subprocess.Popen("python -V", shell=True, stdout=subprocess.PIPE, bufsize=1,
#                              universal_newlines=True) as p:
#        for line in p.stdout:
#       print(line, end='')  # process line here
#       print(line.find('Python'))
#       if line.find('Python') != -1:
#           print('passherePythonOK')
#               # do nothing, python already install
#       else:
#           os.system('".\Ress\python-3.11.3-amd64.exe"')

# except (Exception) as e:
#        print(e)
#        messagebox.showerror('Erreur', 'la connexion avec votre Orphée a échoué')


def installation_python():
    install_python_helper()
    pop.update()
    time.sleep(2)
    os.system('".\Ress\python-3.11.3-amd64.exe"')

def installation_pilote():
    os.system('".\Ress\CP210x_Windows_Drivers\CP210xVCPInstaller_x64.exe"')



def connexion_en_cours():
    global pop
    # os.system("export AMPY_PORT=/dev/tty.SLAB_USBtoUART")
    # print(os.system("ampy --port /dev/tty.SLAB_USBtoUART ls"))
    # os.system("esptool.py erase_flash")
    # result = subprocess.run(["esptool.py", "-c", "export AMPY_PORT=/dev/tty.SLAB_USBtoUART"])
    # result2 = subprocess.run(["esptool.py", "-c", "erase_flash"])
    # subprocess.run("esptool.py erase_flash", stderr=True, shell=True)
    try:
        import esptool
    except ImportError as e:
        os.system('python -m pip install esptool')
        pass  # module doesn't exist, deal with it.

    try:
        import pyserial
    except ImportError as e:
        os.system('python -m pip install pyserial')
        pass  # module doesn't exist, deal with it.

    try:
        with subprocess.Popen("esptool.py erase_flash", shell=True, stdout=subprocess.PIPE, bufsize=1,
                              universal_newlines=True) as p:
            global connexion_ok
            connexion_ok = True
            for line in p.stdout:

                print(line, end='')  # process line here
                print(line.find('successfully'))
                if line.find('successfully') != -1:
                    print('passhereSucces')
                    result_display_connexion.config(text='Initialisation terminée')
                    result_display_connexion.update()
                    connexion_ok = False
                    time.sleep(0.5)
                    connect_succes()
                else:
                    if line and connexion_ok == True:
                        print(connexion_ok)
                        print('passhere')
                        result_display_connexion.config(text='Connexion en cours')
                        result_display_connexion.update()

                line = line.split(":")
                invalid_string = 'A fatal error occurred'
                # print(line[0])
                if line[0] == invalid_string:
                    raise Exception('Erreur, la connexion a échoué')
                invalid_string2 = 'serial.serialutil.SerialException'
                if line[0] == invalid_string2:
                    raise Exception("Votre produit s'est déconnecté")

        pop.mainloop()

    except(OSError) as ee:
        print('OSerror')
    except (Exception) as e:
        print(e)
        messagebox.showerror('Erreur', 'la connexion avec votre Orphée a échoué')


def flash_orphee():
    try:

        with subprocess.Popen("esptool.py write_flash 0x01000 ress/firmware-prod.bin", shell=True,
                              stdout=subprocess.PIPE, bufsize=1,
                              universal_newlines=True) as p:

            for line in p.stdout:
                # fResultat = Toplevel(root)
                # labelResult = Label(fResultat, text="La programmation va commencer,attendez que cela commence").pack()
                print(line, end='')  # process line here
                linesplit = line.split(":")
                invalid_string = 'A fatal error occurred'
                invalid_string2 = 'serial.serialutil.SerialException'
                purcent_string = '%'
                end_prog = '100%'
                print(line.find('%'))
                findpurcent = line.find('%')
                findend = line.count('100%')
                print(' findend = ', findend)
                if line[findpurcent] == purcent_string:
                    if line[findpurcent - 3] == '(':
                        result_display_prog.config(text=line[findpurcent - 2:findpurcent + 1])
                    elif line[findpurcent - 5] == '(':
                        result_display_prog.config(text=line[findpurcent - 4:findpurcent + 1])
                    else:
                        result_display_prog.config(text=line[findpurcent - 3:findpurcent + 1])
                    result_display_prog.update()
                if findpurcent == 30:
                    maj_succes()
                    result_display_prog.update()
                if linesplit[0] == invalid_string:
                    raise Exception('Erreur, la connexion a échoué')
                if linesplit[0] == invalid_string2:
                    raise Exception("Votre produit s'est déconnecté")

    except(OSError, Exception) as e:
        messagebox.showerror('Erreur', 'la connexion avec votre Orphée a échoué')

    # os.system("esptool.py --port /dev/tty.SLAB_USBtoUART write_flash 0x01000 ./esptool/firmware-prod.bin")


root = Tk()


def exit_btn():
    pop.destroy()
    pop.update()


def connect_succes():
    global pop
    pop = Toplevel(root)
    pop.title("Initialisation OK")
    pop.iconbitmap(r'ress/ORPHEE_Favicon.ico')

    global imgtodisplay
    # img = (Image.open("logoAnimation.png"))
    # resized_image = img.resize((200, 200))
    # new_image = ImageTk.PhotoImage(resized_image)
    imgtodisplay = PhotoImage(file='ress/logoAnimation.png')

    pop_label = Label(pop, text='Initialisation terminé, passez maintenant a la mise a jour !')
    pop_label.pack(pady=10)

    my_frame = Frame(pop)
    my_frame.pack(pady=5)

    # display_picture = Label(my_frame, image=imgtodisplay, borderwidth=0)
    # display_picture.grid(row=0, column=0, padx=10)

    yes = Button(my_frame, text='OK', command=lambda: exit_btn())
    yes.grid(row=0, column=1, pady=10, padx=10)


def maj_succes():
    global pop
    pop = Toplevel(root)
    pop.title("Mise a jour réussi")
    # pop.geometry('250x150')
    pop.iconbitmap(r'ress/ORPHEE_Favicon.ico')

    global imgtodisplay
    imgtodisplay = PhotoImage(file="ress/logoAnimation.png")

    pop_label = Label(pop, text='Félicitations, la mise à jour a été réalisée avec succès !')
    pop_label.pack(pady=10)
    pop_label = Label(pop, text='Votre Orphée va redémarrer dans quelques secondes.')
    pop_label.pack(pady=10)
    pop_label = Label(pop,
                      text='La mise à jour de votre Orphée a réinitialisée le paramétrage.')
    pop_label.pack(pady=10)
    pop_label = Label(pop,
                      text="Veuillez paramétrer à nouveau les heures de coucher/réveil ainsi que les autres "
                           "fonctionnalités.")
    pop_label.pack(pady=10)

    my_frame = Frame(pop)
    my_frame.pack(pady=5)

    display_picture = Label(my_frame, image=imgtodisplay, borderwidth=0)
    display_picture.grid(row=0, column=0, padx=10)

    yes = Button(my_frame, text='OK', command=lambda: exit_btn())
    yes.grid(row=0, column=1, padx=10)


def install_python_helper():
    global pop
    pop = Toplevel(root)
    pop.title("Marche a suivre")
    # pop.geometry('250x150')
    pop.iconbitmap(r'ress/ORPHEE_Favicon.ico')

    global imgtodisplay
    global imgtodisplay2
    imgtodisplay = PhotoImage(file="ress/install.png")
    imgtodisplay2 = PhotoImage(file="ress/succes.png")

    pop_label = Label(pop,
                      text="Bonjour, pour que le programmateur puisse fonctionner correctement, nous avons besoin d'installer l'outil Python !")
    pop_label.pack(pady=5)
    pop_label = Label(pop,
                      text=" Avant de lancer l'installation, selectionnez l'option 'Add Python.exe to PATH' comme montrez ci dessous")
    pop_label.pack(pady=5)
    pop_label = Label(pop, text='Cliquez ensuite sur "Install Now" (ne fermez pas cette fenetre tout de suite)')
    pop_label.pack(pady=5)
    my_frame = Frame(pop)
    my_frame.pack(pady=5)
    display_picture = Label(my_frame, image=imgtodisplay, borderwidth=1)
    display_picture.pack(padx=5, pady=2)

    pop_label = Label(pop, text="Sur l'ecran de fin, il faut appuyez sur 'Disable Path Length limit' puis cliquez sur 'Close'")
    pop_label.pack(pady=5)

    my_frame2 = Frame(pop)
    my_frame2.pack(pady=5)

    display_picture = Label(my_frame2, image=imgtodisplay2, borderwidth=1)
    display_picture.pack(padx=5, pady=2)

    yes = Button(my_frame2, text='OK', command=lambda: exit_btn())
    yes.pack(padx=10)


Label(root,
      text=" Bonjour, bienvenue sur le programme de mise à jour d'Orphée",
      justify=CENTER).grid(row=0, columnspan=3, pady=10)
root.title("Orphée")
root.iconbitmap(r"ress/ORPHEE_Favicon.ico")
Button(root, text=" Etape 1 - Installation d'outil de mise en route ", command=installation_python,
       justify=CENTER).grid(row=1, column=0, pady=10)

Button(root, text="             Etape 1bis - Pilote périphérique               ", command=installation_pilote,
       justify=CENTER).grid(row=2, column=0, pady=10)

Button(root, text="       Etape 2 - Lancer la connexion a Orphée       ", command=connexion_en_cours,
       justify=CENTER).grid(row=3, column=0, pady=10)

Button(root, text="       Etape 3 - Lancer la mise a jour d'Orphée      ", command=flash_orphee).grid(row=4, column=0, columnspan=1,
                                                                                       pady=10)

result_display_prog = Label(root, text="0%")
result_display_prog.grid(row=4, column=1, columnspan=2, pady=10)
result_display_connexion = Label(root, text="")
result_display_connexion.grid(row=3, column=1, columnspan=2, pady=10, padx=10)
Label(root, text="      ", justify=CENTER).grid(row=6, columnspan=2)
# Label(root, text="      ", justify=CENTER).grid(row=6, columnspan=2)
# Label(root, text="Programme éditée par Orphee", justify=CENTER).grid(row=8, columnspan=2)
Label(root, text="  Pour toute question, vous pouvez nous contacter par email :  contact@mon-orphee.fr    ",
      justify=CENTER).grid(row=10, columnspan=2,pady=5)

root.mainloop()
