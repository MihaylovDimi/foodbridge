"""Step definitions for the user account scenarios."""

from behave import given, then, when
from django.contrib.auth import get_user_model
from django.urls import reverse

PASSWORD = "Surplus-food-2026"
ROLE_CODES = {"donor": "DONOR", "charity": "CHARITY"}


@given("I am on the {role} registration page")
def step_open_registration(context, role):
    context.register_url = reverse(f"accounts:register_{role}")
    context.response = context.client.get(context.register_url)
    assert context.response.status_code == 200


@given('an account already exists with the email "{email}"')
def step_existing_account(context, email):
    get_user_model().objects.create_user(
        username="existing", email=email, password=PASSWORD, role="DONOR"
    )


@given("I am logged in as a {role}")
def step_logged_in(context, role):
    user = get_user_model().objects.create_user(
        username=role, email=f"{role}@test.test",
        password=PASSWORD, role=ROLE_CODES[role],
    )
    context.client.force_login(user)


@when('I register with the username "{username}" and the email "{email}"')
def step_register(context, username, email):
    context.username = username
    context.response = context.client.post(
        context.register_url,
        {
            "username": username,
            "email": email,
            "organisation_name": "Test Organisation",
            "password1": PASSWORD,
            "password2": PASSWORD,
        },
    )


@when("I open the {area} area")
def step_open_area(context, area):
    context.response = context.client.get(reverse(f"accounts:{area}_area"))


@then('a {role} account "{username}" is created')
def step_account_created(context, role, username):
    user = get_user_model().objects.get(username=username)
    assert user.role == ROLE_CODES[role], f"Role was {user.role}"


@then("I am taken to the {area} area")
def step_taken_to_area(context, area):
    assert context.response.status_code == 302
    assert context.response.url == reverse(f"accounts:{area}_area")


@then('I see the error "{text}"')
def step_see_error(context, text):
    assert text in context.response.content.decode(), "Error not shown"


@then('no account "{username}" is created')
def step_no_account(context, username):
    exists = get_user_model().objects.filter(username=username).exists()
    assert not exists, f"Account {username} was created"


@then("the registration is {result}")
def step_registration_result(context, result):
    users = get_user_model().objects.filter(username=context.username)
    expected = result == "accepted"
    assert users.exists() == expected, f"Expected {result}"


@then("access is refused")
def step_access_refused(context):
    assert context.response.status_code == 403


@given("I am logged in as an admin")
def step_logged_in_admin(context):
    user = get_user_model().objects.create_user(
        username="admin",
        email="admin@test.test",
        password=PASSWORD,
        role="ADMIN",
    )
    context.client.force_login(user)
