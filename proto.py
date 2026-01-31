class protocol:
    @staticmethod
    #פרוטוקול שליחת הודעה בשביל להעביר פקודה
    def create_msg(type_of_order,the_msg):
        """
           Handling create_message protocol,
           We create a message with a type of order and the desirable content that is needed to be sent.

        """
        return f"#{type_of_order}#{the_msg}"
    # פרוטוקול החזרת תשובה אחרי ששלחו לנו תשובה
    @staticmethod
    def get_msg(type_of_msg):
        """
           Handling get_message protocol,
           For each type of message we send the matching message that comes with it.

        """
        if type_of_msg == "100":
            return f"#{type_of_msg}# recevied succefully"
        elif type_of_msg == "200":
            return f"#{type_of_msg}# empty string"
        elif type_of_msg == "300":
            return f"#{type_of_msg}# the server took the picture"
        elif type_of_msg == "400":
            return f"#{type_of_msg}# the server took control of the mouse"
        elif type_of_msg == "700":
            return f"#{type_of_msg}# the server gived the data"
        else:
            return f"#{type_of_msg}# Error"
