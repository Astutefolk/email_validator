import re
import smtplib
import dns.resolver
from colorama import init, Fore
from time import sleep

# Initialize colorama
init(autoreset=True)

# Regular expression for validating an email address
email_regex = re.compile(
    r"(^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$)"
)

def is_valid_format(email):
    """Check if the email format is valid."""
    return re.match(email_regex, email) is not None

def get_mx_record(domain):
    """Get MX record for the domain."""
    resolver = dns.resolver.Resolver()
    resolver.nameservers = ['8.8.8.8', '8.8.4.4']  # Google's public DNS servers
    resolver.timeout = 10
    resolver.lifetime = 10
    try:
        mx_records = resolver.resolve(domain, 'MX')
        mx_record = str(mx_records[0].exchange)
        return mx_record
    except Exception as e:
        print(f"Failed to get MX record for {domain}: {e}")
        return None

def check_mailbox(email, mx_record):
    """Check if the email mailbox exists."""
    try:
        # Establish connection to the SMTP server
        server = smtplib.SMTP(mx_record, 25)
        server.set_debuglevel(0)
        server.helo()
        server.mail('test@example.com')
        code, message = server.rcpt(email)
        server.quit()

        # Check if the email is valid
        if code == 250:
            return True
        else:
            return False
    except smtplib.SMTPServerDisconnected:
        print(f"Connection unexpectedly closed for {email}")
        return False
    except smtplib.SMTPConnectError as e:
        print(f"Connection error for {email}: {e}")
        return False
    except Exception as e:
        print(f"Verification failed for {email}: {e}")
        return False

def verify_email(email):
    """Verify email through multiple steps."""
    if not is_valid_format(email):
        print(f"Invalid email format: {email}")
        return False

    domain = email.split('@')[1]
    mx_record = get_mx_record(domain)
    if not mx_record:
        return False

    return check_mailbox(email, mx_record)

def extract_provider(email):
    """Extract the email provider."""
    provider = email.split('@')[1]
    return provider

def process_emails(input_file, output_file):
    """Process emails from the input file and write results to the output file."""
    with open(input_file, 'r') as f:
        lines = f.readlines()

    with open(output_file, 'w') as f:
        for line in lines:
            try:
                email, password = line.strip().split(':', 1)
            except ValueError:
                print(f"Skipping invalid line: {line.strip()}")
                continue

            is_active = verify_email(email)
            provider = extract_provider(email)
            if is_active:
                f.write(f"{email},{provider},True\n")
                print(f"{Fore.GREEN}Processed {email}: Provider = {provider}, Active = True")
            else:
                f.write(f"{email},{provider},False\n")
                print(f"{Fore.RED}Processed {email}: Provider = {provider}, Active = False")

# Usage
input_file = 'emails.txt'
output_file = 'verified_emails.csv'
process_emails(input_file, output_file)
