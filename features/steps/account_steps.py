"""Step definitions for the user account scenarios."""

from behave import given, then, when
from django.contrib.auth import get_user_model
from django.urls import reverse

PASSWORD = "Surplus-food-2026"


@given("I am on the donor registration page")
def step_open_donor_registration(context):
    context.response = context.client.get(
        reverse("accounts:register_donor")
    )
    assert context.response.status_code == 200


@given('an account already exists with the email "{email}"')
def step_existing_account(context, email):
    get_user_model().objects.create_user(
        username="existing", email=email, password=PASSWORD, role="CHARITY"
    )


@given("I am logged in as a donor")
def step_logged_in_donor(context):
    donor = get_user_model().objects.create_user(
        username="donor", email="donor@test.test",
        password=PASSWORD, role="DONOR",
    )
    context.client.force_login(donor)


@when('I register with the username "{username}" and the email "{email}"')
def step_register(context, username, email):
    context.response = context.client.post(
        reverse("accounts:register_donor"),
        {
            "username": username,
            "email": email,
            "organisation_name": "Green Grocer Ltd",
            "password1": PASSWORD,
            "password2": PASSWORD,
        },
    )


@when("I open the charity area")
def step_open_charity_area(context):
    context.response = context.client.get(reverse("accounts:charity_area"))


@then('a donor account "{username}" is created')
def step_donor_created(context, username):
    user = get_user_model().objects.get(username=username)
    assert user.role == "DONOR", f"Role was {user.role}"


@then("I am taken to the donor area")
def step_taken_to_donor_area(context):
    assert context.response.status_code == 302
    assert context.response.url == reverse("accounts:donor_area")


@then('I see the error "{text}"')
def step_see_error(context, text):
    assert text in context.response.content.decode(), "Error not shown"


@then('no account "{username}" is created')
def step_no_account(context, username):
    exists = get_user_model().objects.filter(username=username).exists()
    assert not exists, f"Account {username} was created"


@then("access is refused")
def step_access_refused(context):
    assert context.response.status_code == 403
